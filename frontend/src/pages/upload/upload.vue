<template>
  <view class="page">
    <view class="title">上传报价单</view>
    <view class="hint">选择 Excel 报价单（.xlsx）。交期等空字段会高亮并提示。</view>
    <FilePicker :disabled="uploading" @change="onFile" />
    <view v-if="uploading" class="hint">正在上传并解析...</view>
    <view v-if="loading" class="hint">正在读取报价单...</view>
    <view v-if="error" class="error">{{ error }}</view>

    <view v-if="quoteId" class="summary">
      <view>供应商：{{ supplierName || '未识别' }}</view>
      <view>文件：{{ fileName }}</view>
      <view>状态：{{ parseStatus }}</view>
      <view>共 {{ items.length }} 条商品</view>
    </view>

    <view v-for="item in items" :key="item.id" class="card">
      <view class="card-title">{{ item.product_name || '未命名商品' }} {{ item.specification }}</view>
      <view class="grid">
        <view v-for="field in fields" :key="field.key" class="field" :class="'field-' + field.key">
          <text class="label">{{ field.label }}</text>
          <input
            class="cell"
            :class="{ empty: isBlank(item[field.key]) }"
            v-model="item[field.key]"
          />
        </view>
      </view>
      <view v-if="warningsOf(item).length" class="warn">{{ warningsOf(item).join('；') }}</view>
      <button class="save" :disabled="item.saving" @click="saveItem(item)">
        {{ item.saving ? '保存中...' : '保存' }}
      </button>
      <view v-if="item.saved" class="ok">已保存</view>
      <view v-if="item.error" class="error">{{ item.error }}</view>
    </view>
  </view>
</template>

<script>
import { h } from 'vue'
import { getQuote, updateQuoteItem, uploadQuote } from '../../api/quotes.js'

const FilePicker = {
  name: 'FilePicker',
  props: {
    disabled: { type: Boolean, default: false },
  },
  emits: ['change'],
  setup(props, { emit }) {
    return () =>
      h('input', {
        id: 'quote-file',
        type: 'file',
        accept: '.xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        class: 'file-input',
        disabled: props.disabled,
        onChange: (event) => {
          const target = event.target
          const file = target && target.files && target.files[0]
          if (target) target.value = ''
          emit('change', file || null)
        },
      })
  },
}

const FIELDS = [
  { key: 'product_name', label: '商品名称' },
  { key: 'specification', label: '规格' },
  { key: 'unit', label: '单位' },
  { key: 'quantity', label: '数量' },
  { key: 'unit_price', label: '单价' },
  { key: 'freight', label: '运费' },
  { key: 'payment_term', label: '账期' },
  { key: 'lead_time', label: '交期' },
  { key: 'moq', label: '最小起订量' },
  { key: 'remark', label: '备注' },
]

function isBlank(value) {
  return value === null || value === undefined || String(value).trim() === ''
}

function blankToNull(value) {
  if (isBlank(value)) return null
  return String(value).trim()
}

function numOrNull(value) {
  if (isBlank(value)) return null
  const number = Number(String(value).trim())
  return Number.isFinite(number) ? number : null
}

function errorMessage(err, fallback) {
  const detail = err && err.data && err.data.detail
  if (typeof detail === 'string') return detail
  return fallback
}

function showValue(value) {
  if (value === null || value === undefined) return ''
  return String(value)
}

export default {
  components: { FilePicker },
  data() {
    return {
      fields: FIELDS,
      quoteId: '',
      supplierName: '',
      fileName: '',
      parseStatus: '',
      items: [],
      uploading: false,
      loading: false,
      error: '',
    }
  },
  onLoad(query) {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    const fromQuery = query && query.id ? String(query.id) : ''
    const fromStorage = uni.getStorageSync('caiyibi_open_quote_id') || ''
    this.quoteId = fromQuery || fromStorage
    if (this.quoteId) this.loadQuote()
  },
  onShow() {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  },
  methods: {
    isBlank,
    warningsOf(item) {
      const warnings = []
      for (let index = 0; index < FIELDS.length; index += 1) {
        const field = FIELDS[index]
        if (isBlank(item[field.key])) warnings.push('缺少' + field.label)
      }
      return warnings
    },
    async onFile(file) {
      if (!file || this.uploading) return
      const name = file.name || ''
      if (!name.toLowerCase().endsWith('.xlsx')) {
        this.error = '请上传 .xlsx 文件'
        return
      }
      this.uploading = true
      this.error = ''
      try {
        const quote = await uploadQuote(file)
        uni.setStorageSync('caiyibi_open_quote_id', quote.id)
        this.applyQuote(quote)
        uni.redirectTo({ url: '/pages/upload/upload?id=' + quote.id })
      } catch (err) {
        this.error = errorMessage(err, '上传失败')
      } finally {
        this.uploading = false
      }
    },
    async loadQuote() {
      this.loading = true
      this.error = ''
      try {
        const quote = await getQuote(this.quoteId)
        this.applyQuote(quote)
      } catch (err) {
        this.error = errorMessage(err, '读取报价单失败')
      } finally {
        this.loading = false
      }
    },
    applyQuote(quote) {
      this.quoteId = quote.id
      this.supplierName = quote.supplier_name || ''
      this.fileName = quote.original_filename || ''
      this.parseStatus = quote.parse_status || ''
      const failed = quote.raw_extracted && quote.raw_extracted.error
      if (quote.parse_status === 'failed') {
        this.error = failed || '解析失败'
      }
      this.items = (quote.items || []).map((item) => this.toEditable(item))
    },
    toEditable(item) {
      const editable = {
        id: item.id,
        saving: false,
        saved: false,
        error: '',
      }
      for (let index = 0; index < FIELDS.length; index += 1) {
        const key = FIELDS[index].key
        editable[key] = showValue(item[key])
      }
      return editable
    },
    async saveItem(item) {
      item.error = ''
      item.saved = false
      const numericKeys = ['quantity', 'unit_price', 'freight']
      for (let index = 0; index < numericKeys.length; index += 1) {
        const key = numericKeys[index]
        if (!isBlank(item[key]) && numOrNull(item[key]) === null) {
          item.error = '数量、单价、运费需要是数字'
          return
        }
      }
      item.saving = true
      try {
        const updated = await updateQuoteItem(item.id, {
          product_name: blankToNull(item.product_name),
          specification: blankToNull(item.specification),
          unit: blankToNull(item.unit),
          quantity: numOrNull(item.quantity),
          unit_price: numOrNull(item.unit_price),
          freight: numOrNull(item.freight),
          payment_term: blankToNull(item.payment_term),
          lead_time: blankToNull(item.lead_time),
          moq: blankToNull(item.moq),
          remark: blankToNull(item.remark),
        })
        const next = this.toEditable(updated)
        next.saved = true
        const position = this.items.findIndex((row) => row.id === item.id)
        if (position >= 0) this.items.splice(position, 1, next)
      } catch (err) {
        item.error = errorMessage(err, '保存失败')
        item.saving = false
      }
    },
  },
}
</script>

<style>
.page {
  padding: 48rpx 40rpx 80rpx;
  max-width: 920px;
}

.title {
  font-size: 44rpx;
  font-weight: 600;
  margin-bottom: 16rpx;
}

.hint {
  color: #8c8c8c;
  font-size: 28rpx;
  margin-bottom: 16rpx;
}

.file-input {
  display: block;
  margin: 24rpx 0 32rpx;
}

.summary {
  margin: 12rpx 0 28rpx;
  font-size: 30rpx;
  line-height: 1.7;
}

.card {
  border: 1px solid #f0f0f0;
  border-radius: 16rpx;
  padding: 24rpx;
  margin-bottom: 24rpx;
  background: #fff;
}

.card-title {
  font-size: 32rpx;
  font-weight: 600;
  margin-bottom: 16rpx;
}

.grid {
  display: flex;
  flex-wrap: wrap;
}

.field {
  width: 50%;
  box-sizing: border-box;
  padding-right: 16rpx;
  margin-bottom: 16rpx;
}

.label {
  color: #595959;
  font-size: 24rpx;
}

.cell {
  border: 1px solid #d9d9d9;
  border-radius: 8rpx;
  padding: 12rpx 16rpx;
  margin-top: 8rpx;
  background: #fff;
}

.cell.empty,
.cell.empty input {
  background: #fff7e6;
  border-color: #fa8c16;
}

.warn {
  color: #d46b08;
  font-size: 26rpx;
  margin-top: 8rpx;
}

.save {
  margin-top: 12rpx;
  background: #1677ff;
  color: #fff;
}

.ok {
  margin-top: 12rpx;
  color: #389e0b;
}

.error {
  margin-top: 16rpx;
  color: #cf1322;
}
</style>
