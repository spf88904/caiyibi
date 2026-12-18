<template>
  <view class="page">
    <view class="title">历史比价</view>
    <view class="hint">点开可回看结果并再次导出。</view>
    <view v-if="loading" class="hint">加载中...</view>
    <view v-if="error" class="error">{{ error }}</view>

    <view v-for="row in sessions" :key="row.id" class="row" @click="open(row.id)">
      <view class="name">{{ (row.supplier_names || []).filter(Boolean).join(' vs ') || '比价会话' }}</view>
      <view class="sub">{{ row.group_count }} 个比价组 · {{ formatTime(row.created_at) }}</view>
    </view>

    <view v-if="!loading && !sessions.length" class="hint">暂无历史比价。</view>
    <button class="btn ghost" @click="goQuotes">返回报价单列表</button>
  </view>
</template>

<script>
import { listCompareSessions } from '../../api/compare.js'

export default {
  data() {
    return {
      sessions: [],
      loading: false,
      error: '',
    }
  },
  onShow() {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      this.error = ''
      try {
        this.sessions = await listCompareSessions()
      } catch (err) {
        this.error = '加载历史失败'
      } finally {
        this.loading = false
      }
    },
    formatTime(value) {
      if (!value) return ''
      return String(value).replace('T', ' ').slice(0, 19)
    },
    open(id) {
      uni.setStorageSync('caiyibi_compare_session_id', id)
      uni.navigateTo({ url: '/pages/compare/result?id=' + id })
    },
    goQuotes() {
      uni.navigateTo({ url: '/pages/quotes/quotes' })
    },
  },
}
</script>

<style>
.page {
  padding: 48rpx 40rpx 100rpx;
}

.title {
  font-size: 44rpx;
  font-weight: 600;
  margin-bottom: 12rpx;
}

.hint {
  color: #8c8c8c;
  margin-bottom: 24rpx;
  font-size: 28rpx;
}

.row {
  padding: 24rpx 0;
  border-bottom: 1px solid #f0f0f0;
}

.name {
  font-size: 32rpx;
  font-weight: 600;
}

.sub {
  margin-top: 8rpx;
  color: #8c8c8c;
  font-size: 26rpx;
}

.btn.ghost {
  margin-top: 40rpx;
  background: #f5f5f5;
  color: #262626;
}

.error {
  color: #cf1322;
  margin-bottom: 16rpx;
}
</style>
