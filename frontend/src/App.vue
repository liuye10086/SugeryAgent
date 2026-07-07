<script setup lang="ts">
</script>

<template>
  <div id="app-container">
    <header class="app-header">
      <router-link to="/" class="app-logo">🏥 手术咨询 Agent</router-link>
      <nav class="app-nav">
        <router-link to="/user">用户端</router-link>
        <router-link to="/admin">管理端</router-link>
      </nav>
    </header>
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #f5f7fa;
  color: #2c3e50;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.app-logo {
  font-size: 18px;
  font-weight: 700;
  color: #409eff;
  text-decoration: none;
}

.app-nav a {
  margin-left: 20px;
  color: #606266;
  text-decoration: none;
  font-size: 14px;
  padding: 6px 12px;
  border-radius: 4px;
  transition: all 0.2s;
}

.app-nav a:hover,
.app-nav a.router-link-active {
  color: #409eff;
  background: #ecf5ff;
}

.app-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}
</style>
