<script>
export default {
  onLaunch() {
    const token = uni.getStorageSync('caiyibi_token')
    if (!token) {
      uni.reLaunch({ url: '/pages/login/login' })
    }
  },
}
</script>

<style>
/*每个页面公共css */
</style>
