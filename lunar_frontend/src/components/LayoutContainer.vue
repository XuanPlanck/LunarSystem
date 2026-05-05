<template>
  <div class="app-shell">
    <Sidebar />
    <section class="app-main">
      <AppHeader />
      <main class="content-shell">
        <router-view />
      </main>
    </section>
  </div>
</template>

<script setup>
import Sidebar from './Sidebar.vue'
import AppHeader from './AppHeader.vue'
</script>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  color: var(--color-text-primary);
}

.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: linear-gradient(180deg, rgba(15, 15, 35, 0.96), rgba(14, 14, 28, 1));
}

.content-shell {
  flex: 1;
  padding: 24px;
  overflow: auto;
}

@media (max-width: 960px) {
  .app-shell {
    flex-direction: column;
  }
}
</style>
