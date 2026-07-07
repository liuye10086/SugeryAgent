<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { listPendingReviews, getProcedure } from '@/api/client'

const reviews = ref<any[]>([])
const loading = ref(false)
const procedureInfo = ref<any>(null)

async function loadReviews() {
  loading.value = true
  try {
    const res = await listPendingReviews()
    reviews.value = res.data
  } catch (e: any) {
    console.error('加载审核列表失败:', e.message)
  } finally {
    loading.value = false
  }
}

async function loadProcedure() {
  try {
    const res = await getProcedure('LC-001')
    procedureInfo.value = res.data
  } catch (e: any) {
    console.error('加载术式信息失败:', e.message)
  }
}

onMounted(() => {
  loadReviews()
  loadProcedure()
})
</script>

<template>
  <div class="admin-page">
    <h2>⚙️ 管理后台</h2>

    <!-- 术式概览 -->
    <div v-if="procedureInfo" class="procedure-card">
      <h3>{{ procedureInfo.name }}（{{ procedureInfo.code }}）</h3>
      <p>科室：{{ procedureInfo.department }} · 入路：{{ procedureInfo.approach }}</p>
      <p>步骤数：{{ procedureInfo.steps?.length || 0 }}</p>
    </div>

    <!-- 审核队列 -->
    <div class="review-section">
      <h3>待审核视频 ({{ reviews.length }})</h3>
      <button class="btn-refresh" @click="loadReviews">刷新</button>

      <div v-if="loading" class="loading">加载中...</div>

      <div v-if="!loading && reviews.length === 0" class="empty">
        <p>暂无待审核视频</p>
        <p class="empty-hint">上传视频并完成 VLM 自动分割后，结果将出现在这里</p>
      </div>

      <div v-for="review in reviews" :key="review.review_id" class="review-card">
        <div class="review-header">
          <span class="video-id">Video #{{ review.video_id }}</span>
          <span class="status-badge pending">待审核</span>
        </div>
        <div class="review-stats">
          自动采纳：{{ review.auto_approved_count }} 段 · 需人工：{{ review.manual_review_count }} 段
        </div>
        <div class="segment-list">
          <div
            v-for="seg in review.segments"
            :key="seg.id"
            class="segment-row"
            :class="'confidence-' + seg.confidence"
          >
            <span class="seg-step">{{ seg.step_code }}</span>
            <span class="seg-title">{{ seg.step_title || '—' }}</span>
            <span class="seg-time">{{ formatTime(seg.start_time) }} - {{ formatTime(seg.end_time) }}</span>
            <span class="seg-confidence" :class="seg.confidence">
              {{ seg.confidence === 'high' ? '🟢' : seg.confidence === 'medium' ? '🟡' : '🔴' }}
              {{ seg.confidence }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts">
function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.admin-page {
  max-width: 900px;
  margin: 0 auto;
}

h2 { margin-bottom: 24px; }

.procedure-card {
  background: #fff;
  border-radius: 8px;
  padding: 16px 20px;
  margin-bottom: 24px;
}

.procedure-card h3 {
  margin-bottom: 4px;
}

.procedure-card p {
  color: #909399;
  font-size: 13px;
}

.review-section {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.review-section h3 {
  display: inline;
  margin-right: 12px;
}

.btn-refresh {
  padding: 4px 12px;
  border: 1px solid #dcdfe6;
  background: #fff;
  border-radius: 4px;
  cursor: pointer;
}

.loading, .empty {
  padding: 32px;
  text-align: center;
  color: #909399;
}

.empty-hint {
  font-size: 12px;
  margin-top: 8px;
  color: #c0c4cc;
}

.review-card {
  margin-top: 16px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 12px 16px;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.video-id {
  font-weight: 600;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.status-badge.pending {
  background: #fdf6ec;
  color: #e6a23c;
}

.review-stats {
  font-size: 12px;
  color: #909399;
  margin-bottom: 12px;
}

.segment-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.segment-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 13px;
}

.segment-row.confidence-high {
  background: #f0f9eb;
  border-left: 3px solid #67c23a;
}

.segment-row.confidence-medium {
  background: #fdf6ec;
  border-left: 3px solid #e6a23c;
}

.segment-row.confidence-low {
  background: #fef0f0;
  border-left: 3px solid #f56c6c;
}

.seg-step { font-weight: 600; min-width: 60px; }
.seg-title { flex: 1; }
.seg-time { color: #909399; font-size: 12px; min-width: 120px; }
.seg-confidence { font-size: 11px; }
</style>
