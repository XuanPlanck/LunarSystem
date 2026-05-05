import { createRouter, createWebHistory } from 'vue-router'
import LayoutContainer from '@/components/LayoutContainer.vue'

const Home        = () => import('@/views/Home.vue')
const Datasets    = () => import('@/views/Datasets.vue')
const TechMethod  = () => import('@/views/TechMethod.vue')
const Models      = () => import('@/views/Models.vue')
const Training    = () => import('@/views/Training.vue')
const Inference   = () => import('@/views/Inference.vue')
const Evaluation  = () => import('@/views/Evaluation.vue')
const Experiments = () => import('@/views/Experiments.vue')

const routes = [
  {
    path: '/',
    component: LayoutContainer,
    children: [
      { path: '',           name: 'Home',         component: Home,         meta: { title: 'LUNAR 复现平台 - 首页' } },
      { path: 'tech',       name: 'TechMethod',   component: TechMethod,   meta: { title: '技术方法' } },
      { path: 'training',   name: 'Training',     component: Training,     meta: { title: '交互式遗忘工作台' } },
      { path: 'datasets',   name: 'Datasets',     component: Datasets,     meta: { title: '数据集资源' } },
      { path: 'models',     name: 'Models',       component: Models,       meta: { title: '模型管理' } },
      { path: 'evaluation', name: 'Evaluation',   component: Evaluation,   meta: { title: '评估结果' } },
      { path: 'experiments',name: 'Experiments',  component: Experiments,  meta: { title: '实验列表' } },
      { path: 'inference',  name: 'Inference',    component: Inference,    meta: { title: '模型对话' } },
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL || '/'),
  routes,
  scrollBehavior(to, from, savedPosition) {
    return savedPosition ?? { top: 0 }
  }
})

router.beforeEach((to, from, next) => {
  if (to.meta.title) document.title = to.meta.title
  next()
})

export default router