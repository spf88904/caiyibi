<template>
  <view class="page">
    <view class="title">比价结果</view>
    <view v-if="loading" class="hint">加载中...</view>
    <view v-if="error" class="error">{{ error }}</view>

    <view v-if="insights.length" class="insights">
      <view class="section">综合提示</view>
      <view v-for="(tip, index) in insights" :key="index" class="tip">{{ tip }}</view>
    </view>

    <view v-for="group in groups" :key="group.group_name" class="card">
      <view class="group-name">{{ group.group_name }}</view>
      <scroll-view scroll-x class="table-scroll">
        <view class="table">
          <view class="tr head">
            <view class="th sticky">字段</view>
            <view v-for="offer in group.offers" :key="offer.item_id" class="th">
              {{ offer.supplier_name }}
              <text v-if="isBest(group, offer, 'unit')" class="mark">单价优</text>
              <text v-if="isBest(group, offer, 'effective')" class="mark eff">有效优</text>
            </view>
          </view>
          <view class="tr" v-for="row in rows" :key="row.key">
            <view class="td sticky">{{ row.label }}</view>
            <view
              v-for="offer in group.offers"
              :key="offer.item_id + row.key"
              class="td"
              :class="{ missing: row.key === 'lead_time' && isMissing(offer, '交期') }"
            >
              {{ cell(offer, row.key) }}
            </view>
          </view>
          <view class="tr">
            <view class="td sticky">缺失字段</view>
            <view
              v-for="offer in group.offers"
              :key="offer.item_id + '-missing'"
              class="td"
              :class="{ missing: (offer.missing_fields || []).length }"
            >
              {{ (offer.missing_fields || []).join('；') || '-' }}
            </view>
          </view>
        </view>
      </scroll-view>
    </view>

    <view class="actions">
      <button class="btn" :disabled="!sessionId || exporting" @click="exportXlsx">
        {{ exporting ? '导出中...' : '导出 Excel' }}
      </button>
      <button class="btn ghost" @click="goHistory">历史比价</button>
      <button class="btn ghost" @click="goQuotes">返回列表</button>
    </view>
  </view>
</template>

<script>
import { getCompareSession, downloadCompareExport } from '../../api/compare.js'

const ROWS = [
  { key: 'unit_price', label: '单价' },
  { key: 'quantity', label: '数量' },
  { key: 'shipping_cost', label: '运费' },
  { key: 'effective_unit_price', label: '有效单价' },
  { key: 'payment_term', label: '账期' },
  { key: 'lead_time', label: '交期' },
]

export default {
  data() {
    return {
      sessionId: '',
      groups: [],
      insights: [],
      rows: ROWS,
      loading: false,
      exporting: false,
      error: '',
    }
  },
  onLoad(query) {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    this.sessionId = (query && query.id) || uni.getStorageSync('caiyibi_compare_session_id') || ''
    if (!this.sessionId) {
      this.error = '缺少比价会话'
      return
    }
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      this.error = ''
      try {
        const session = await getCompareSession(this.sessionId)
        const result = session.result || {}
        this.groups = result.groups || []
        this.insights = result.insights || []
      } catch (err) {
        this.error = '加载比价结果失败'
      } finally {
        this.loading = false
      }
    },
    cell(offer, key) {
      const value = offer[key]
      if (value === null || value === undefined || value === '') return '-'
      return String(value)
    },
    isMissing(offer, label) {
      return (offer.missing_fields || []).indexOf(label) >= 0
    },
    isBest(group, offer, kind) {
      const best = kind === 'unit' ? group.best_by_unit_price : group.best_by_effective_price
      return best && best.item_id === offer.item_id
    },
    async exportXlsx() {
      if (!this.sessionId || this.exporting) return
      this.exporting = true
      try {
        const blob = await downloadCompareExport(this.sessionId)
        const url = URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = 'compare-' + this.sessionId + '.xlsx'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        URL.revokeObjectURL(url)
      } catch (err) {
        this.error = '导出失败'
      } finally {
        this.exporting = false
      }
    },
    goHistory() {
      uni.navigateTo({ url: '/pages/compare/history' })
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
  margin-bottom: 16rpx;
}

.hint {
  color: #8c8c8c;
}

.section {
  font-weight: 600;
  margin-bottom: 8rpx;
}

.insights {
  margin-bottom: 24rpx;
  padding: 20rpx;
  background: #fff7e6;
  border-radius: 12rpx;
}

.tip {
  color: #ad6800;
  font-size: 26rpx;
  line-height: 1.6;
}

.card {
  margin-bottom: 28rpx;
  border: 1px solid #f0f0f0;
  border-radius: 16rpx;
  padding: 20rpx;
  background: #fff;
}

.group-name {
  font-size: 32rpx;
  font-weight: 600;
  margin-bottom: 12rpx;
}

.table-scroll {
  width: 100%;
}

.table {
  min-width: 100%;
  display: inline-block;
}

.tr {
  display: flex;
  border-bottom: 1px solid #f5f5f5;
}

.tr.head {
  background: #fafafa;
}

.th,
.td {
  min-width: 180rpx;
  padding: 12rpx 16rpx;
  font-size: 24rpx;
  box-sizing: border-box;
}

.th.sticky,
.td.sticky {
  position: sticky;
  left: 0;
  background: #fff;
  min-width: 140rpx;
  font-weight: 600;
  z-index: 1;
}

.tr.head .th.sticky {
  background: #fafafa;
}

.mark {
  display: inline-block;
  margin-left: 8rpx;
  color: #389e0b;
  font-size: 20rpx;
}

.mark.eff {
  color: #0958d9;
}

.missing {
  background: #fff7e6;
  color: #d46b08;
}

.actions {
  margin-top: 24rpx;
}

.btn {
  margin-bottom: 16rpx;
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
