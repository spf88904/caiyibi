<template>
  <view class="page">
    <view class="title">注册采易比</view>
    <input class="input" v-model="email" type="text" placeholder="邮箱" />
    <input class="input" v-model="password" password placeholder="密码（至少 6 位）" />
    <input class="input" v-model="confirmPassword" password placeholder="确认密码" />
    <button class="btn" :disabled="loading" @click="onRegister">{{ loading ? '提交中...' : '注册' }}</button>
    <view class="link" @click="goLogin">已有账号？去登录</view>
    <view v-if="error" class="error">{{ error }}</view>
  </view>
</template>

<script>
import { register } from '../../api/auth.js'

export default {
  data() {
    return {
      email: '',
      password: '',
      confirmPassword: '',
      error: '',
      loading: false,
    }
  },
  methods: {
    async onRegister() {
      this.error = ''
      if (!this.email || !this.password || !this.confirmPassword) {
        this.error = '请填写邮箱和密码'
        return
      }
      if (this.password.length < 6) {
        this.error = '密码至少 6 位'
        return
      }
      if (this.password !== this.confirmPassword) {
        this.error = '两次密码不一致'
        return
      }
      this.loading = true
      try {
        await register(this.email.trim(), this.password)
        uni.redirectTo({ url: '/pages/login/login' })
      } catch (err) {
        const detail = err && err.data && err.data.detail
        this.error = typeof detail === 'string' ? detail : '注册失败'
      } finally {
        this.loading = false
      }
    },
    goLogin() {
      uni.redirectTo({ url: '/pages/login/login' })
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
