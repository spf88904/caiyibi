<template>
  <view class="page">
    <view class="title">登录采易比</view>
    <input class="input" v-model="email" type="text" placeholder="邮箱" />
    <input class="input" v-model="password" password placeholder="密码" />
    <button class="btn" :disabled="loading" @click="onLogin">{{ loading ? '登录中...' : '登录' }}</button>
    <view class="link" @click="goRegister">没有账号？去注册</view>
    <view v-if="error" class="error">{{ error }}</view>
  </view>
</template>

<script>
import { login } from '../../api/auth.js'

export default {
  data() {
    return {
      email: '',
      password: '',
      error: '',
      loading: false,
    }
  },
  methods: {
    async onLogin() {
      this.error = ''
      if (!this.email || !this.password) {
        this.error = '请填写邮箱和密码'
        return
      }
      this.loading = true
      try {
        const data = await login(this.email.trim(), this.password)
        uni.setStorageSync('caiyibi_token', data.access_token)
        uni.reLaunch({ url: '/pages/index/index' })
      } catch (err) {
        const detail = err && err.data && err.data.detail
        this.error = typeof detail === 'string' ? detail : '登录失败'
      } finally {
        this.loading = false
      }
    },
    goRegister() {
      uni.navigateTo({ url: '/pages/register/register' })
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
  margin-bottom: 48rpx;
}

.input {
  border: 1px solid #d9d9d9;
  border-radius: 12rpx;
  padding: 20rpx 24rpx;
  margin-bottom: 24rpx;
}

.btn {
  margin-top: 12rpx;
  background: #1677ff;
  color: #fff;
}

.link {
  margin-top: 32rpx;
  color: #1677ff;
  text-align: center;
}

.error {
  margin-top: 24rpx;
  color: #cf1322;
  text-align: center;
}
</style>
