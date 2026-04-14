const app = getApp()

Page({
  data: {
    totalTested: 0
  },

  onLoad() {
    this.fetchStats()
  },

  fetchStats() {
    wx.request({
      url: `${app.globalData.baseUrl}/api/stats`,
      success: (res) => {
        if (res.data && res.data.total_tested) {
          this.setData({ totalTested: res.data.total_tested })
        }
      }
    })
  },

  startDiagnose() {
    wx.navigateTo({ url: '/pages/diagnose/diagnose' })
  },

  goAbout() {
    wx.navigateTo({ url: '/pages/about/about' })
  }
})
