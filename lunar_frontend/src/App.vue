<template>
  <div class="provider-shell">
    <div class="background-layer"></div>
    <div class="provider-content">
      <div class="root-app">
        <div class="main-container">
          <router-view v-slot="{ Component, route }">
            <keep-alive>
              <component :is="Component" :key="route.name" v-if="route.meta.keepAlive" />
            </keep-alive>
            <component :is="Component" :key="route.name" v-if="!route.meta.keepAlive" />
          </router-view>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
html, body, #app {
  min-height: 100%;
}

#app {
  background: radial-gradient(circle at top left, rgba(24, 144, 255, 0.12), transparent 25%), var(--color-bg);
}

.provider-shell {
  min-height: 100vh;
  position: relative;
  background: radial-gradient(circle at top right, rgba(19, 194, 194, 0.16), transparent 20%),
    radial-gradient(circle at bottom left, rgba(114, 46, 209, 0.16), transparent 18%),
    var(--color-bg);
}

.background-layer {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.04), transparent);
  pointer-events: none;
}

.provider-content {
  position: relative;
}

.root-app {
  min-height: 100vh;
  width: 100%;
}

.main-container {
  min-height: 100vh;
  width: 100%;
}
</style>
