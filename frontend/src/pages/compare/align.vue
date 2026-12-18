<template>
  <view class="page">
    <view class="title">对齐确认</view>
    <view class="hint">默认按「商品名称 + 规格」精确匹配。可改组名以合并/拆分。</view>
    <view v-if="loading" class="hint">准备预对齐...</view>
    <view v-if="error" class="error">{{ error }}</view>

    <view v-for="(group, index) in groups" :key="index" class="card">
      <view class="label">比价组名</view>
      <input class="input" v-model="group.name" />
      <view v-for="item in group.items" :key="item.key" class="item">
        <view class="supplier">{{ item.supplier }}</view>
        <view class="product">{{ item.product_name || '未命名' }} {{ item.specification || '' }}</view>
        <view class="price">单价 {{ show(item.unit_price) }} · 运费 {{ show(item.freight) }}</view>
      </view>
    </view>

    <button class="btn" :disabled="submitting || !groups.length" @click="submit">
      {{ submitting ? '比价中...' : '确认对齐并比价' }}
    </button>
  </view>
</template>

<script>
import { getQuote } from '../../api/quotes.js'
import { createCompare } from '../../api/compare.js'

function show(value) {
  if (value === null || value === undefined || value === '') return '-'
  return String(value)
}

function matchKey(item) {
  const name = (item.product_name || '').trim()
  const spec = (item.specification || '').trim()
  if (!name && !spec) return null
  return name + '||' + spec
}

export default {
  data() {
    return {
      quoteIds: [],
      quotes: [],
      groups: [],
      loading: false,
      submitting: false,
      error: '',
    }
  },
  onLoad() {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    const raw = uni.getStorageSync('caiyibi_compare_quote_ids') || ''
    this.quoteIds = String(raw)
      .split(',')
      .map((id) => id.trim())
      .filter(Boolean)
    if (this.quoteIds.length < 2 || this.quoteIds.length > 3) {
      this.error = '请先勾选 2～3 份报价单'
      return
    }
    this.prepare()
  },
  methods: {
    show,
    async prepare() {
      this.loading = true
      this.error = ''
      try {
        const quotes = []
        for (let i = 0; i < this.quoteIds.length; i += 1) {
          quotes.push(await getQuote(this.quoteIds[i]))
        }
        this.quotes = quotes
        this.groups = this.buildGroups(quotes)
      } catch (err) {
        this.error = '加载报价单失败'
      } finally {
        this.loading = false
      }
    },
    buildGroups(quotes) {
      const buckets = {}
      quotes.forEach((quote) => {
        ;(quote.items || []).forEach((item) => {
          const key = matchKey(item)
          if (!key) return
          if (!buckets[key]) buckets[key] = []
          buckets[key].push({
            key: quote.id + ':' + item.id,
            quote_id: quote.id,
            item_id: item.id,
            supplier: quote.supplier_name || quote.original_filename,
            product_name: item.product_name,
            specification: item.specification,
            unit_price: item.unit_price,
            freight: item.freight,
          })
        })
      })
      const groups = []
      let solo = 1
      Object.keys(buckets).forEach((key) => {
        const items = buckets[key]
        const quoteSet = {}
        items.forEach((row) => {
          quoteSet[row.quote_id] = true
        })
        const [name, spec] = key.split('||')
        const label = spec ? name + ' ' + spec : name
        if (Object.keys(quoteSet).length >= 2) {
          groups.push({ name: label.trim() || '比价组', items })
        } else {
          groups.push({ name: '未对齐-' + solo, items })
          solo += 1
        }
      })
      return groups
    },
    async submit() {
      if (this.submitting) return
      const alignment = {}
      this.groups.forEach((group) => {
        const name = (group.name || '').trim() || '比价组'
        group.items.forEach((item) => {
          alignment[item.key] = name
        })
      })
      this.submitting = true
      this.error = ''
      try {
        const session = await createCompare({
          quote_ids: this.quoteIds,
          alignment,
        })
        uni.setStorageSync('caiyibi_compare_session_id', session.session_id)
        uni.redirectTo({ url: '/pages/compare/result?id=' + session.session_id })
      } catch (err) {
        const detail = err && err.data && err.data.detail
        this.error = typeof detail === 'string' ? detail : '比价失败'
      } finally {
        this.submitting = false
      }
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

.card {
  border: 1px solid #f0f0f0;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 24rpx;
  background: #fff;
}

.label {
  color: #595959;
  font-size: 24rpx;
}

.input {
  border: 1px solid #d9d9d9;
  border-radius: 8rpx;
  padding: 12rpx 16rpx;
  margin: 12rpx 0 20rpx;
}

.item {
  padding: 12rpx 0;
  border-top: 1px solid #f5f5f5;
}

.supplier {
  font-weight: 600;
  font-size: 28rpx;
}

.product,
.price {
  color: #595959;
  font-size: 26rpx;
  margin-top: 4rpx;
}

.btn {
  background: #1677ff;
  color: #fff;
}

.error {
  color: #cf1322;
  margin-bottom: 16rpx;
}
</style>
