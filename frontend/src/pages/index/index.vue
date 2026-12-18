<template>
  <view class="page">
    <view class="title">采易比</view>
    <view v-if="email" class="email">当前邮箱：{{ email }}</view>
    <view v-else class="hint">正在加载账号...</view>
    <button class="btn" @click="goQuotes">报价单列表 / 比价</button>
    <button class="btn ghost" @click="goUpload">上传报价单</button>
    <button class="btn ghost" @click="goHistory">历史比价</button>
  </view>
</template>

<script>
import { getMe } from '../../api/auth.js'

export default {
  data() {
    return {
      email: '',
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
  },
}
</script>

<style>
.page {
  padding: 80rpx 48rpx;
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
</style>
