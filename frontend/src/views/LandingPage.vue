<script setup lang="ts">
</script>

<template>
  <div class="landing">
    <h1>🏥 手术咨询 AI 学习平台</h1>
    <p class="subtitle">面向医学生与住院医的手术视频智能学习系统</p>

    <div class="cards">
      <router-link to="/user" class="card card-user">
        <span class="card-icon">🎓</span>
        <h3>用户端</h3>
        <p>查询手术视频 · 分步学习 · AI 问答</p>
      </router-link>

      <router-link to="/admin" class="card card-admin">
        <span class="card-icon">⚙️</span>
        <h3>管理端</h3>
        <p>上传视频 · AI 分割审核 · 素材管理</p>
      </router-link>
    </div>

    <div class="info">
      <p>当前阶段：MVP · 术式：腹腔镜胆囊切除术</p>
      <p>后端：<code>http://localhost:8000</code> · API 文档：<a href="http://localhost:8000/docs" target="_blank">/docs</a></p>
    </div>
  </div>
</template>

<style scoped>
.landing {
  text-align: center;
  padding-top: 60px;
}

.landing h1 {
  font-size: 32px;
  margin-bottom: 8px;
}

.subtitle {
  color: #909399;
  font-size: 16px;
  margin-bottom: 48px;
}

.cards {
  display: flex;
  gap: 24px;
  justify-content: center;
  flex-wrap: wrap;
}

.card {
  width: 260px;
  padding: 32px 24px;
  border-radius: 12px;
  text-decoration: none;
  color: inherit;
  transition: transform 0.2s, box-shadow 0.2s;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.card-user {
  background: linear-gradient(135deg, #ecf5ff 0%, #d9ecff 100%);
  border: 1px solid #b3d8ff;
}

.card-admin {
  background: linear-gradient(135deg, #fef0f0 0%, #fde2e2 100%);
  border: 1px solid #fbc4c4;
}

.card-icon {
  font-size: 40px;
  display: block;
  margin-bottom: 12px;
}

.card h3 {
  font-size: 18px;
  margin-bottom: 8px;
}

.card p {
  color: #606266;
  font-size: 13px;
}

.info {
  margin-top: 48px;
  color: #c0c4cc;
  font-size: 13px;
}

.info code {
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 3px;
}

.info a {
  color: #409eff;
}
</style>
