<script setup lang="ts">
import { ref } from 'vue'
import { submitQuery } from '@/api/client'

const queryText = ref('')
const loading = ref(false)
const result = ref<any>(null)
const error = ref('')

async function handleSubmit() {
  if (!queryText.value.trim()) return

  loading.value = true
  error.value = ''
  try {
    const res = await submitQuery(queryText.value)
    result.value = res.data
  } catch (e: any) {
    error.value = e.message || '查询失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="user-page">
    <h2>🎓 手术学习</h2>

    <!-- 查询输入 -->
    <div class="query-box">
      <textarea
        v-model="queryText"
        placeholder="输入你想了解的手术操作，例如：&#10;• 腹腔镜胆囊切除术怎么做？&#10;• 给我看看 Calot 三角解剖的步骤&#10;• 胆囊切除术有哪些并发症？"
        rows="3"
        @keydown.ctrl.enter="handleSubmit"
      ></textarea>
      <button class="btn-submit" :disabled="loading" @click="handleSubmit">
        {{ loading ? '处理中...' : '查询' }}
      </button>
    </div>

    <!-- 错误 -->
    <div v-if="error" class="error-msg">{{ error }}</div>

    <!-- 结果 -->
    <div v-if="result" class="result-area">
      <div class="result-header">
        <span class="intent-badge">{{ result.intent }}</span>
        <strong>{{ result.procedure_name }}</strong>
      </div>

      <!-- 占位：视频播放器 + 步骤目录 -->
      <div class="video-placeholder">
        <p>📹 {{ result.processing ? '视频正在生成中...' : '拼接视频将在此播放' }}</p>
      </div>

      <!-- 步骤目录 -->
      <div v-if="result.step_directory?.length" class="step-directory">
        <h4>步骤目录</h4>
        <div
          v-for="step in result.step_directory"
          :key="step.step_number"
          class="step-item"
          :class="{ missing: step.is_missing }"
        >
          <span class="step-num">{{ step.step_number }}</span>
          <span class="step-title">{{ step.step_title }}</span>
          <span v-if="step.is_missing" class="missing-badge">素材缺失</span>
          <span v-else class="step-time">{{ step.start_time }}s</span>
        </div>
      </div>
    </div>

    <!-- 提示 -->
    <div class="hint">
      <p>💡 视频拼接功能将在阶段 3 实现。当前可先查看 <code>GET /api/procedures/LC-001/steps</code> 获取步骤列表。</p>
    </div>
  </div>
</template>

<style scoped>
.user-page {
  max-width: 800px;
  margin: 0 auto;
}

h2 {
  margin-bottom: 24px;
}

.query-box {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.query-box textarea {
  flex: 1;
  padding: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  font-size: 14px;
  resize: vertical;
  font-family: inherit;
}

.btn-submit {
  padding: 12px 24px;
  background: #409eff;
  color: #fff;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  white-space: nowrap;
}

.btn-submit:disabled {
  background: #a0cfff;
  cursor: not-allowed;
}

.error-msg {
  color: #f56c6c;
  margin-bottom: 12px;
}

.result-area {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  margin-top: 16px;
}

.result-header {
  margin-bottom: 16px;
}

.intent-badge {
  display: inline-block;
  background: #ecf5ff;
  color: #409eff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  margin-right: 8px;
}

.video-placeholder {
  width: 100%;
  height: 300px;
  background: #f0f2f5;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  margin-bottom: 16px;
}

.step-directory h4 {
  margin-bottom: 12px;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 12px;
  border-bottom: 1px solid #f0f2f5;
}

.step-item.missing {
  opacity: 0.5;
}

.step-num {
  width: 28px;
  height: 28px;
  background: #409eff;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
}

.step-title {
  flex: 1;
  font-size: 14px;
}

.step-time {
  color: #909399;
  font-size: 12px;
}

.missing-badge {
  background: #fef0f0;
  color: #f56c6c;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 11px;
}

.hint {
  margin-top: 24px;
  padding: 12px;
  background: #fdf6ec;
  border-radius: 8px;
  color: #e6a23c;
  font-size: 13px;
}

.hint code {
  background: #f0f2f5;
  padding: 2px 6px;
  border-radius: 3px;
}
</style>
