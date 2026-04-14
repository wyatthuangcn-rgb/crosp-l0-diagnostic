Page({
  data: {
    result: null,
    discoveries: [],
    stats: {},
    riskLevel: '',
    riskLabel: '',
    riskColor: ''
  },

  onLoad() {
    const result = wx.getStorageSync('diagnosisResult')
    if (!result) {
      wx.redirectTo({ url: '/pages/index/index' })
      return
    }

    // 计算风险等级
    const score = result.stats.risk_score || 0
    let riskLevel, riskLabel, riskColor
    if (score <= 3) {
      riskLevel = 'low'; riskLabel = '风险可控'; riskColor = '#27AE60'
    } else if (score <= 6) {
      riskLevel = 'medium'; riskLabel = '需要关注'; riskColor = '#F39C12'
    } else if (score <= 9) {
      riskLevel = 'high'; riskLabel = '风险偏高'; riskColor = '#E8A838'
    } else {
      riskLevel = 'critical'; riskLabel = '高度暴露'; riskColor = '#E74C3C'
    }

    this.setData({
      result,
      discoveries: result.discoveries || [],
      stats: result.stats || {},
      riskLevel,
      riskLabel,
      riskColor
    })
  },

  goToShare() {
    wx.navigateTo({ url: '/pages/share/share' })
  },

  copyWechat() {
    wx.setClipboardData({
      data: '见微风险助手',
      success: () => {
        wx.showToast({ title: '微信号已复制', icon: 'success' })
      }
    })
  },

  inviteFriend() {
    // 触发转发
  },

  onShareAppMessage() {
    return {
      title: '你的业务暴露了多少风险？3分钟看清',
      path: '/pages/index/index'
    }
  }
})
