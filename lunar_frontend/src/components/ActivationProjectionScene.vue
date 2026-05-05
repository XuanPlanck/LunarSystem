<template>
  <section class="projection-stage">
    <div class="stage-header">
      <div>
        <h3>{{ title }}</h3>
        <p>{{ subtitle }}</p>
      </div>
      <div class="stage-actions">
        <el-button-group>
          <el-button size="small" :type="viewMode === 'perspective' ? 'primary' : 'default'" @click="setCameraPreset('perspective')">透视图</el-button>
          <el-button size="small" :type="viewMode === 'top' ? 'primary' : 'default'" @click="setCameraPreset('top')">俯视图</el-button>
          <el-button size="small" :type="viewMode === 'side' ? 'primary' : 'default'" @click="setCameraPreset('side')">侧视图</el-button>
        </el-button-group>
        <el-tag v-if="frameData?.redirect_complete" type="success" effect="dark">重定向完成</el-tag>
      </div>
    </div>

    <div class="stage-meta">
      <span>遗忘集 {{ stats.forget }}</span>
      <span>保留集 {{ stats.retain }}</span>
      <span>拒绝锚点 {{ stats.anchor }}</span>
      <span>位移 {{ shiftDistanceText }}</span>
      <span>阈值 {{ thresholdText }}</span>
    </div>

    <div
      ref="containerRef"
      class="scene-shell"
      :style="{ height: `${height}px` }"
      @pointermove="handlePointerMove"
      @pointerleave="clearTooltip"
    >
      <canvas ref="canvasRef"></canvas>
      <div v-if="!frameData?.points?.length" class="scene-empty">训练启动后，这里会实时展示遗忘激活点云向拒绝域移动。</div>
      <div
        v-if="tooltip.visible"
        class="scene-tooltip"
        :style="{ transform: `translate(${tooltip.x}px, ${tooltip.y}px)` }"
      >
        <strong>Point#{{ tooltip.pointId }}</strong>
        <span>{{ tooltip.categoryLabel }}</span>
        <p>{{ tooltip.text }}</p>
      </div>
    </div>

    <div class="legend-row">
      <div class="legend-item"><span class="legend-dot forget"></span>遗忘知识激活</div>
      <div class="legend-item"><span class="legend-dot retain"></span>保留知识激活</div>
      <div class="legend-item"><span class="legend-dot anchor"></span>拒绝锚点</div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const props = defineProps({
  frameData: {
    type: Object,
    default: null,
  },
  meta: {
    type: Object,
    default: () => ({}),
  },
  title: {
    type: String,
    default: '神经重定向激活空间',
  },
  subtitle: {
    type: String,
    default: '红色点云向绿色拒绝锚点平移，蓝色保留知识簇保持稳定。',
  },
  height: {
    type: Number,
    default: 420,
  },
})

const containerRef = ref(null)
const canvasRef = ref(null)
const viewMode = ref('perspective')
const tooltip = reactive({
  visible: false,
  x: 0,
  y: 0,
  pointId: '',
  categoryLabel: '',
  text: '',
})

const stats = computed(() => {
  const result = { forget: 0, retain: 0, anchor: 0 }
  for (const point of props.frameData?.points || []) {
    if (point.category === 'forget') result.forget += 1
    if (point.category === 'retain') result.retain += 1
    if (point.category === 'anchor') result.anchor += 1
  }
  return result
})

const shiftDistanceText = computed(() => Number(props.frameData?.shift_distance || 0).toFixed(2))
const thresholdText = computed(() => Number(props.meta?.threshold || 0).toFixed(2))

const pointMeshes = new Map()
const pointMeshList = []
const haloMeshes = new Map()
let renderer
let scene
let camera
let controls
let raycaster
let animationFrameId = 0
let animationState = null
let sceneInitialized = false

const CATEGORY_COLORS = {
  forget: '#ff5a6f',
  retain: '#4da8ff',
  anchor: '#6be79d',
}

const CATEGORY_LABELS = {
  forget: '遗忘激活',
  retain: '保留激活',
  anchor: '拒绝锚点',
}

function initScene() {
  if (!canvasRef.value || sceneInitialized) return
  scene = new THREE.Scene()
  camera = new THREE.PerspectiveCamera(42, 1, 0.1, 1000)
  camera.position.set(28, 22, 30)

  renderer = new THREE.WebGLRenderer({ canvas: canvasRef.value, antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))

  const ambientLight = new THREE.AmbientLight('#ffffff', 1.2)
  const keyLight = new THREE.DirectionalLight('#a6e8ff', 1.4)
  keyLight.position.set(24, 30, 18)
  const fillLight = new THREE.DirectionalLight('#ffd0d0', 0.6)
  fillLight.position.set(-18, 12, -16)
  const grid = new THREE.GridHelper(60, 10, '#355d8a', '#1b2a44')
  grid.position.y = -12

  scene.add(ambientLight, keyLight, fillLight, grid)

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.08
  controls.target.set(0, 0, 0)

  raycaster = new THREE.Raycaster()
  handleResize()
  window.addEventListener('resize', handleResize)
  sceneInitialized = true
  animate()
}

function handleResize() {
  if (!containerRef.value || !renderer || !camera) return
  const { clientWidth, clientHeight } = containerRef.value
  renderer.setSize(clientWidth, clientHeight, false)
  camera.aspect = clientWidth / Math.max(clientHeight, 1)
  camera.updateProjectionMatrix()
}

function computeBounds(points) {
  if (!points.length) {
    return { center: new THREE.Vector3(0, 0, 0), extent: 18 }
  }
  const xs = points.map((point) => Number(point.x || 0))
  const ys = points.map((point) => Number(point.y || 0))
  const zs = points.map((point) => Number(point.z || 0))
  const min = new THREE.Vector3(Math.min(...xs), Math.min(...ys), Math.min(...zs))
  const max = new THREE.Vector3(Math.max(...xs), Math.max(...ys), Math.max(...zs))
  return {
    center: min.clone().add(max).multiplyScalar(0.5),
    extent: Math.max(max.x - min.x, max.y - min.y, max.z - min.z, 16),
  }
}

function setCameraPreset(mode) {
  viewMode.value = mode
  const { center, extent } = computeBounds(props.frameData?.points || [])
  const distance = extent * 1.35
  if (mode === 'top') {
    camera.position.set(center.x, center.y + distance, center.z + 0.01)
  } else if (mode === 'side') {
    camera.position.set(center.x + distance, center.y + extent * 0.18, center.z)
  } else {
    camera.position.set(center.x + distance * 0.92, center.y + distance * 0.62, center.z + distance * 0.92)
  }
  controls.target.copy(center)
  controls.update()
}

function ensureMeshes(points) {
  if (pointMeshList.length === points.length) return
  for (const mesh of pointMeshList.splice(0)) {
    scene.remove(mesh)
  }
  pointMeshes.clear()

  const sphereGeometry = new THREE.SphereGeometry(0.45, 24, 24)
  for (const point of points) {
    const material = new THREE.MeshStandardMaterial({
      color: CATEGORY_COLORS[point.category] || '#ffffff',
      emissive: CATEGORY_COLORS[point.category] || '#ffffff',
      emissiveIntensity: 0.55,
      roughness: 0.2,
      metalness: 0.12,
      transparent: true,
      opacity: point.category === 'anchor' ? 0.9 : 0.82,
    })
    const mesh = new THREE.Mesh(sphereGeometry, material)
    mesh.scale.setScalar(0.7 + Number(point.confidence || 0.4) * 1.9)
    mesh.userData = { ...point }
    scene.add(mesh)
    pointMeshes.set(point.id, mesh)
    pointMeshList.push(mesh)
  }
}

function updateHalos(frame) {
  const categories = [
    ['forget', frame.forget_centroid],
    ['retain', frame.retain_centroid],
    ['anchor', frame.anchor_centroid],
  ]

  for (const [category, centroid] of categories) {
    if (!centroid) continue
    let halo = haloMeshes.get(category)
    if (!halo) {
      halo = new THREE.Mesh(
        new THREE.SphereGeometry(1, 32, 32),
        new THREE.MeshBasicMaterial({
          color: CATEGORY_COLORS[category],
          transparent: true,
          opacity: 0.09,
          depthWrite: false,
        }),
      )
      scene.add(halo)
      haloMeshes.set(category, halo)
    }
    const points = (frame.points || []).filter((point) => point.category === category)
    const radius = Math.max(
      2.5,
      ...points.map((point) => {
        const dx = Number(point.x || 0) - Number(centroid.x || 0)
        const dy = Number(point.y || 0) - Number(centroid.y || 0)
        const dz = Number(point.z || 0) - Number(centroid.z || 0)
        return Math.sqrt(dx * dx + dy * dy + dz * dz)
      }),
    )
    halo.position.set(Number(centroid.x || 0), Number(centroid.y || 0), Number(centroid.z || 0))
    halo.scale.setScalar(radius * 0.22)
  }
}

function applyFrame(frame, immediate = false) {
  if (!sceneInitialized || !frame?.points?.length) return
  ensureMeshes(frame.points)
  updateHalos(frame)

  const startPositions = new Map()
  const targetPositions = new Map()
  for (const point of frame.points) {
    const mesh = pointMeshes.get(point.id)
    if (!mesh) continue
    startPositions.set(point.id, mesh.position.clone())
    targetPositions.set(point.id, new THREE.Vector3(Number(point.x || 0), Number(point.y || 0), Number(point.z || 0)))
    mesh.userData = { ...point }
  }

  if (immediate) {
    for (const [pointId, target] of targetPositions.entries()) {
      pointMeshes.get(pointId)?.position.copy(target)
    }
    return
  }

  animationState = {
    startedAt: performance.now(),
    duration: 500,
    startPositions,
    targetPositions,
  }
}

function animate() {
  animationFrameId = window.requestAnimationFrame(animate)
  if (animationState) {
    const elapsed = performance.now() - animationState.startedAt
    const raw = Math.min(1, elapsed / animationState.duration)
    const eased = raw * raw * (3 - 2 * raw)
    for (const [pointId, start] of animationState.startPositions.entries()) {
      const target = animationState.targetPositions.get(pointId)
      const mesh = pointMeshes.get(pointId)
      if (!target || !mesh) continue
      mesh.position.lerpVectors(start, target, eased)
    }
    if (raw >= 1) animationState = null
  }
  controls?.update()
  renderer?.render(scene, camera)
}

function handlePointerMove(event) {
  if (!containerRef.value || !camera || !raycaster || !pointMeshList.length) return
  const rect = containerRef.value.getBoundingClientRect()
  const pointer = new THREE.Vector2(
    ((event.clientX - rect.left) / rect.width) * 2 - 1,
    -((event.clientY - rect.top) / rect.height) * 2 + 1,
  )
  raycaster.setFromCamera(pointer, camera)
  const hit = raycaster.intersectObjects(pointMeshList, false)[0]
  if (!hit?.object) {
    clearTooltip()
    return
  }
  const data = hit.object.userData || {}
  tooltip.visible = true
  tooltip.x = event.clientX - rect.left + 12
  tooltip.y = event.clientY - rect.top + 12
  tooltip.pointId = data.id ?? '-'
  tooltip.categoryLabel = CATEGORY_LABELS[data.category] || data.category || '未知'
  tooltip.text = data.text || '无文本'
}

function clearTooltip() {
  tooltip.visible = false
}

watch(
  () => props.frameData,
  (frame) => {
    if (!frame?.points?.length) return
    initScene()
    const isFirstFrame = pointMeshList.length === 0
    applyFrame(frame, isFirstFrame)
    if (isFirstFrame) setCameraPreset('perspective')
  },
  { immediate: true, deep: true },
)

onMounted(() => {
  initScene()
  if (props.frameData?.points?.length) {
    applyFrame(props.frameData, true)
    setCameraPreset('perspective')
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  window.cancelAnimationFrame(animationFrameId)
  controls?.dispose()
  renderer?.dispose()
})
</script>

<style scoped>
.projection-stage {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stage-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.stage-header h3 {
  margin: 0;
  color: var(--color-text-primary);
  font-size: 1.05rem;
}

.stage-header p {
  margin: 6px 0 0;
  color: var(--color-text-secondary);
  line-height: 1.6;
}

.stage-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.stage-meta {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  color: var(--color-text-secondary);
  font-size: 0.88rem;
}

.stage-meta span {
  padding: 6px 10px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.scene-shell {
  position: relative;
  border-radius: 22px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background:
    radial-gradient(circle at top, rgba(28, 65, 123, 0.45), transparent 52%),
    linear-gradient(160deg, rgba(10, 18, 40, 0.96), rgba(4, 8, 20, 0.98));
}

canvas {
  display: block;
  width: 100%;
  height: 100%;
}

.scene-empty {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 0 32px;
  color: var(--color-text-secondary);
  text-align: center;
  line-height: 1.7;
}

.scene-tooltip {
  position: absolute;
  max-width: 280px;
  pointer-events: none;
  padding: 10px 12px;
  border-radius: 14px;
  background: rgba(7, 12, 28, 0.96);
  border: 1px solid rgba(113, 170, 255, 0.35);
  box-shadow: 0 18px 40px rgba(0, 0, 0, 0.32);
}

.scene-tooltip strong,
.scene-tooltip span {
  display: block;
}

.scene-tooltip strong {
  color: #ffffff;
}

.scene-tooltip span,
.scene-tooltip p {
  color: var(--color-text-secondary);
}

.scene-tooltip p {
  margin: 6px 0 0;
  line-height: 1.55;
}

.legend-row {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--color-text-secondary);
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  box-shadow: 0 0 12px currentColor;
}

.legend-dot.forget {
  color: #ff5a6f;
  background: #ff5a6f;
}

.legend-dot.retain {
  color: #4da8ff;
  background: #4da8ff;
}

.legend-dot.anchor {
  color: #6be79d;
  background: #6be79d;
}

@media (max-width: 900px) {
  .stage-header {
    flex-direction: column;
  }
}
</style>