const app = getApp()

// 4组递进题目
const GROUPS = [
  {
    title: '基础画像',
    desc: '先了解你的业务基本面',
    questions: [
      {
        key: 'q1',
        text: '你主要做哪个品种？',
        options: ['有色金属', '黑色系', '农产品', '能源化工', '其他']
      },
      {
        key: 'q2',
        text: '你的年贸易规模大概在？',
        options: ['500万以下', '500万-2000万', '2000万-1亿', '1亿以上']
      },
      {
        key: 'q3',
        text: '你的交易模式主要是？',
        options: ['基本现货', '现货为主偶尔对冲', '期现结合', '期货为主']
      }
    ]
  },
  {
    title: '决策习惯',
    desc: '你怎么判断一笔生意该不该做',
    questions: [
      {
        key: 'q4',
        text: '你做交易决策主要靠？',
        options: ['拍板直觉', '算利润', '系统模型', '综合评估']
      },
      {
        key: 'q5',
        text: '过去一年，你因为没想到的事情吃过亏吗？',
        options: ['没有', '有但不大', '有且不小', '经常']
      },
      {
        key: 'q6',
        text: '最近一次意外损失大概是什么类型？',
        options: ['价格突变', '物流延误', '客户违约', '供应商问题', '没有过']
      }
    ]
  },
  {
    title: '运营暴露',
    desc: '你的业务链条里有哪些薄弱环节',
    questions: [
      {
        key: 'q7',
        text: '你的货物从发货到到货一般多久？',
        options: ['一周内', '1-2周', '1-3月', '3月以上']
      },
      {
        key: 'q8',
        text: '运输过程中遇到意外状况的频率？',
        options: ['很少', '偶尔', '经常', '常态']
      },
      {
        key: 'q9',
        text: '你的前三大客户占总业务量？',
        options: ['30%以下', '30-50%', '50-70%', '70%以上']
      }
    ]
  },
  {
    title: '风险意识',
    desc: '最后一个部分',
    questions: [
      {
        key: 'q10',
        text: '如果你的主要供应商突然断供，你的应急方案？',
        options: ['有备选方案', '能找到但需要时间', '很难找到', '不可能']
      },
      {
        key: 'q11',
        text: '你上次认真调整风险策略是什么时候？',
        options: ['最近3个月', '半年左右', '一年以前', '没怎么调过']
      },
      {
        key: 'q12',
        text: '你觉得自己的业务最弱的环节是？',
        options: ['市场判断', '资金流动性', '物流供应链', '说不清']
      },
      {
        key: 'q13',
        text: '你想了解系统化的风险管理方法吗？',
        options: ['很想', '可以了解', '无所谓', '不需要']
      }
    ]
  }
]

Page({
  data: {
    currentGroup: 0,
    totalGroups: GROUPS.length,
    progress: 0,
    group: GROUPS[0],
    answers: {},
    submitting: false
  },

  selectOption(e) {
    const { key } = e.currentTarget.dataset
    const value = e.currentTarget.dataset.value
    this.setData({
      [`answers.${key}`]: value
    })
  },

  nextGroup() {
    const { currentGroup, answers } = this.data
    const group = GROUPS[currentGroup]

    // 检查当前组是否都答了
    const allAnswered = group.questions.every(q => answers[q.key])
    if (!allAnswered) {
      wx.showToast({ title: '请回答所有问题', icon: 'none' })
      return
    }

    if (currentGroup < GROUPS.length - 1) {
      const next = currentGroup + 1
      this.setData({
        currentGroup: next,
        group: GROUPS[next],
        progress: Math.round((next / GROUPS.length) * 100)
      })
    } else {
      this.submit()
    }
  },

  prevGroup() {
    const { currentGroup } = this.data
    if (currentGroup > 0) {
      const prev = currentGroup - 1
      this.setData({
        currentGroup: prev,
        group: GROUPS[prev],
        progress: Math.round((prev / GROUPS.length) * 100)
      })
    }
  },

  submit() {
    this.setData({ submitting: true })
    const { answers } = this.data

    wx.request({
      url: `${app.globalData.baseUrl}/api/diagnose`,
      method: 'POST',
      data: {
        answers,
        source: '小程序'
      },
      success: (res) => {
        if (res.data && res.data.success) {
          // 把结果存到缓存，结果页读取
          wx.setStorageSync('diagnosisResult', res.data)
          wx.navigateTo({ url: '/pages/result/result' })
        } else {
          wx.showToast({ title: '提交失败，请重试', icon: 'none' })
        }
      },
      fail: () => {
        wx.showToast({ title: '网络错误', icon: 'none' })
      },
      complete: () => {
        this.setData({ submitting: false })
      }
    })
  }
})
