App({
  globalData: {
    userInfo: null,
    openid: null,
    baseUrl: 'https://finesight.cn'  // 上线后换成真实域名
  },

  onLaunch() {
    this.login()
  },

  login() {
    wx.login({
      success: (res) => {
        if (res.code) {
          wx.request({
            url: `${this.globalData.baseUrl}/api/wx-login`,
            method: 'POST',
            data: { code: res.code },
            success: (r) => {
              this.globalData.openid = r.data.openid
            }
          })
        }
      }
    })
  }
})
