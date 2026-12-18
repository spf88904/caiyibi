<template>
  <view class="page">
    <view class="title">报价单列表</view>
    <view class="hint">勾选 2～3 份报价单开始比价。也可点进详情编辑。</view>
    <view v-if="loading" class="hint">加载中...</view>
    <view v-if="error" class="error">{{ error }}</view>

    <view v-for="quote in quotes" :key="quote.id" class="row">
      <checkbox
        :checked="selected.includes(quote.id)"
        :disabled="!selected.includes(quote.id) && selected.length >= 3"
        @click.stop="toggle(quote.id)"
      />
      <view class="meta" @click="openQuote(quote.id)">
        <view class="name">{{ quote.supplier_name || '未命名供应商' }}</view>
        <view class="sub">{{ quote.original_filename }} · {{ quote.item_count }} 条 · {{ quote.parse_status }}</view>
      </view>
    </view>

    <view v-if="!loading && !quotes.length" class="hint">暂无报价单，请先上传。</view>

    <view class="actions">
      <button class="btn" :disabled="selected.length < 2 || selected.length > 3" @click="startCompare">
        开始比价（已选 {{ selected.length }}）
      </button>
      <button class="btn ghost" @click="goUpload">上传报价单</button>
      <button class="btn ghost" @click="goHistory">历史比价</button>
    </view>
  </view>
</template>

<script>
import { listQuotes } from '../../api/quotes.js'

export default {
  data() {
    return {
      quotes: [],
      selected: [],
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
        this.quotes = await listQuotes()
        const alive = new Set(this.quotes.map((q) => q.id))
        this.selected = this.selected.filter((id) => alive.has(id))
      } catch (err) {
        this.error = '加载报价单失败'
      } finally {
        this.loading = false
      }
    },
    toggle(id) {
      const index = this.selected.indexOf(id)
      if (index >= 0) {
        this.selected.splice(index, 1)
        return
      }
      if (this.selected.length >= 3) return
      this.selected.push(id)
    },
    openQuote(id) {
      uni.setStorageSync('caiyibi_open_quote_id', id)
      uni.navigateTo({ url: '/pages/upload/upload?id=' + id })
    },
    startCompare() {
      if (this.selected.length < 2 || this.selected.length > 3) return
      uni.setStorageSync('caiyibi_compare_quote_ids', this.selected.join(','))
      uni.navigateTo({ url: '/pages/compare/align' })
    },
    goUpload() {
      uni.navigateTo({ url: '/pages/upload/upload' })
    },
    goHistory() {
      uni.navigateTo({ url: '/pages/compare/history' })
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
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
  padding: 24rpx 0;
  border-bottom: 1px solid #f0f0f0;
}

.meta {
  flex: 1;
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

.actions {
  margin-top: 40rpx;
}

.btn {
  margin-bottom: 20rpx;
  background: #1677ff;
  color: #fff;
}

.btn.ghost {
  background: #f5f5f5;
  color: #262626;
}

.error {
  color: #cf1322;
  margin-bottom: 16rpx;
}
</style>
