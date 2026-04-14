Page({
  data: {
    discoveries: [],
    totalTested: 0,
    posterReady: false,
    saving: false
  },

  onLoad() {
    const result = wx.getStorageSync('diagnosisResult')
    if (result) {
      this.setData({
        discoveries: result.discoveries || [],
        totalTested: result.stats?.total_tested || 0
      })
    }
    this.drawPoster()
  },

  drawPoster() {
    const query = wx.createSelectorQuery()
    query.select('#posterCanvas').fields({ node: true, size: true }).exec((res) => {
      const canvas = res[0].node
      const ctx = canvas.getContext('2d')

      const dpr = wx.getSystemInfoSync().pixelRatio
      const width = 540
      const height = 720

      canvas.width = width * dpr
      canvas.height = height * dpr
      ctx.scale(dpr, dpr)

      // 背景
      ctx.fillStyle = '#1A1A2E'
      ctx.fillRect(0, 0, width, height)

      // 品牌头
      ctx.fillStyle = 'rgba(236,240,241,0.5)'
      ctx.font = '12px sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText('见微风险 · FINESIGHT', width / 2, 40)

      // 分割线
      ctx.strokeStyle = 'rgba(236,240,241,0.15)'
      ctx.beginPath()
      ctx.moveTo(40, 56)
      ctx.lineTo(width - 40, 56)
      ctx.stroke()

      // 主标题
      ctx.fillStyle = '#ECF0F1'
      ctx.font = 'bold 22px sans-serif'
      ctx.textAlign = 'center'
      const count = this.data.discoveries.length
      ctx.fillText(`我测出了 ${count} 个风险信号`, width / 2, 110)

      // 发现列表
      let y = 160
      this.data.discoveries.forEach((d, i) => {
        // 卡片背景
        ctx.fillStyle = 'rgba(255,255,255,0.06)'
        ctx.beginPath()
        ctx.roundRect(40, y, width - 80, 80, 12)
        ctx.fill()

        // 序号圆点
        ctx.fillStyle = '#E8A838'
        ctx.beginPath()
        ctx.arc(68, y + 40, 14, 0, Math.PI * 2)
        ctx.fill()

        // 序号数字
        ctx.fillStyle = '#fff'
        ctx.font = 'bold 14px sans-serif'
        ctx.textAlign = 'center'
        ctx.fillText(`${i + 1}`, 68, y + 45)

        // 发现名称
        ctx.fillStyle = '#ECF0F1'
        ctx.font = 'bold 18px sans-serif'
        ctx.textAlign = 'left'
        ctx.fillText(d.name, 96, y + 46)

        y += 100
      })

      // 钩子文案
      ctx.fillStyle = 'rgba(236,240,241,0.6)'
      ctx.font = '16px sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText('你的风险信号是什么？', width / 2, y + 30)

      // 社会证明
      ctx.fillStyle = 'rgba(236,240,241,0.3)'
      ctx.font = '11px sans-serif'
      ctx.fillText(`已有 ${this.data.totalTested} 人完成测试`, width / 2, y + 60)

      // 底部分割线
      ctx.strokeStyle = 'rgba(236,240,241,0.15)'
      ctx.beginPath()
      ctx.moveTo(40, height - 60)
      ctx.lineTo(width - 40, height - 60)
      ctx.stroke()

      // 底部品牌
      ctx.fillStyle = 'rgba(236,240,241,0.3)'
      ctx.font = '10px sans-serif'
      ctx.textAlign = 'center'
      ctx.fillText('C-ROSP 大宗风险运营系统', width / 2, height - 35)

      // 二维码占位区域
      ctx.fillStyle = 'rgba(255,255,255,0.1)'
      ctx.fillRect(width - 100, height - 120, 50, 50)
      ctx.fillStyle = 'rgba(236,240,241,0.3)'
      ctx.font = '8px sans-serif'
      ctx.fillText('扫码测试', width - 75, height - 62)

      this.setData({ posterReady: true })
    })
  },

  savePoster() {
    if (this.data.saving) return
    this.setData({ saving: true })

    wx.canvasToTempFilePath({
      canvas: wx.createSelectorQuery().select('#posterCanvas').node,
      success: (res) => {
        wx.saveImageToPhotosAlbum({
          filePath: res.tempFilePath,
          success: () => {
            wx.showToast({ title: '已保存到相册', icon: 'success' })
          },
          fail: () => {
            wx.showToast({ title: '保存失败，请授权相册权限', icon: 'none' })
          }
        })
      },
      complete: () => {
        this.setData({ saving: false })
      }
    })
  },

  onShareAppMessage() {
    return {
      title: `我测出了 ${this.data.discoveries.length} 个风险信号`,
      path: '/pages/index/index'
    }
  }
})
