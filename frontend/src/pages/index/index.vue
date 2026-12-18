<template>
  <view class="page">
    <view class="title">采易比</view>
    <view v-if="email" class="email">当前邮箱：{{ email }}</view>
    <view v-else class="hint">正在加载账号...</view>
    <button class="btn" @click="goQuotes">报价单列表 / 比价</button>
    <button class="btn ghost" @click="goUpload">上传报价单</button>
    <button class="btn ghost" @click="goHistory">历史比价</button>

    <view class="feedback">
      <view class="feedback-title">这个功能对你有用吗？有问题/建议写在这里</view>
      <textarea
        class="feedback-input"
        v-model="feedbackContent"
        maxlength="2000"
        placeholder="一句话反馈即可"
      />
      <input class="feedback-email" v-model="feedbackEmail" placeholder="邮箱（可选）" />
      <button class="btn ghost" :disabled="feedbackSending" @click="sendFeedback">
        {{ feedbackSending ? '提交中...' : '提交反馈' }}
      </button>
      <view v-if="feedbackOk" class="ok">已收到，谢谢</view>
      <view v-if="feedbackError" class="error">{{ feedbackError }}</view>
    </view>
  </view>
</template>

<script>
import { getMe } from '../../api/auth.js'
import { submitFeedback } from '../../api/feedback.js'

export default {
  data() {
    return {
      email: '',
      feedbackContent: '',
      feedbackEmail: '',
      feedbackSending: false,
      feedbackOk: false,
      feedbackError: '',
    }
  },
  onShow() {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
      return
    }
    getMe()
      .then((me) => {
        this.email = me.email
      })
      .catch(() => {})
  },
  methods: {
    goQuotes() {
      uni.navigateTo({ url: '/pages/quotes/quotes' })
    },
    goUpload() {
      uni.navigateTo({ url: '/pages/upload/upload' })
    },
    goHistory() {
      uni.navigateTo({ url: '/pages/compare/history' })
    },
    async sendFeedback() {
      const content = (this.feedbackContent || '').trim()
      if (!content) {
        this.feedbackError = '请先填写反馈内容'
        this.feedbackOk = false
        return
      }
      this.feedbackSending = true
      this.feedbackError = ''
      this.feedbackOk = false
      try {
        await submitFeedback({
          content,
          email: (this.feedbackEmail || '').trim() || null,
        })
        this.feedbackOk = true
        this.feedbackContent = ''
      } catch (err) {
        const detail = err && err.data && err.data.detail
        this.feedbackError = typeof detail === 'string' ? detail : '提交失败'
      } finally {
        this.feedbackSending = false
      }
    },
  },
}
</script>

<style>
.page {
  padding: 80rpx 48rpx 120rpx;
}

.title {
  font-size: 44rpx;
  font-weight: 600;
  margin-bottom: 32rpx;
}

.email {
  font-size: 32rpx;
}

.hint {
  color: #8c8c8c;
}

.btn {
  margin-top: 32rpx;
  background: #1677ff;
  color: #fff;
}

.btn.ghost {
  background: #f5f5f5;
  color: #262626;
}

.feedback {
  margin-top: 80rpx;
  padding-top: 40rpx;
  border-top: 1px solid #f0f0f0;
}

.feedback-title {
  font-size: 28rpx;
  color: #595959;
  margin-bottom: 16rpx;
  line-height: 1.5;
}

.feedback-input {
  width: 100%;
  min-height: 160rpx;
  border: 1px solid #d9d9d9;
  border-radius: 8rpx;
  padding: 16rpx;
  box-sizing: border-box;
  margin-bottom: 16rpx;
  background: #fff;
}

.feedback-email {
  width: 100%;
  border: 1px solid #d9d9d9;
  border-radius: 8rpx;
  padding: 16rpx;
  box-sizing: border-box;
  margin-bottom: 8rpx;
  background: #fff;
}

.ok {
  margin-top: 12rpx;
  color: #389e0b;
}

.error {
  margin-top: 12rpx;
  color: #cf1322;
}
</style>
