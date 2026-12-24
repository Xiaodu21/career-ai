<template>
  <div>
    <div class="hero">
      <div class="hero-copy">
        <div class="hero-tag">职航 AI · 课程设计 MVP 演示版</div>
        <h1>让职业方向更清晰，<br />让面试准备更充分</h1>
        <p>
          面向大学生的 AI 职业发展助手：规划方向、梳理能力、生成简历、模拟面试，
          一站式完成求职准备。无需配置密钥即可体验完整流程。
        </p>
        <div class="hero-actions">
          <el-button type="primary" size="large" @click="$router.push('/career')">
            开始职业规划
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
          <el-button size="large" @click="$router.push('/interview')">体验模拟面试</el-button>
        </div>
      </div>
      <div class="hero-art">
        <div class="orb orb-1"></div>
        <div class="orb orb-2"></div>
        <div class="glass-card">
          <div class="glass-row"><span class="glass-dot c1"></span><span>职业方向推荐</span><b>匹配度 86%</b></div>
          <div class="glass-row"><span class="glass-dot c2"></span><span>能力画像分析</span><b>5 项技能</b></div>
          <div class="glass-row"><span class="glass-dot c3"></span><span>模拟面试反馈</span><b>已生成</b></div>
        </div>
      </div>
    </div>

    <div class="section-title" style="margin-top: 28px"><span class="bar"></span>核心功能</div>
    <el-row :gutter="16">
      <el-col
        v-for="item in features"
        :key="item.path"
        :xs="24"
        :sm="12"
        :md="6"
      >
        <div class="feature-card" @click="$router.push(item.path)">
          <div class="feature-icon" :style="{ background: item.bg, color: item.color }">
            <el-icon :size="22"><component :is="item.icon" /></el-icon>
          </div>
          <h3>{{ item.title }}</h3>
          <p>{{ item.desc }}</p>
          <span class="feature-link">立即使用 →</span>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 20px">
      <el-col :xs="24" :md="16">
        <div class="panel-card panel-pad">
          <div class="section-title"><span class="bar"></span>建议的使用顺序</div>
          <el-timeline>
            <el-timeline-item
              v-for="(step, index) in steps"
              :key="step.title"
              :type="index === 0 ? 'primary' : ''"
              :timestamp="`第 ${index + 1} 步`"
            >
              <strong>{{ step.title }}</strong>
              <div class="muted">{{ step.desc }}</div>
            </el-timeline-item>
          </el-timeline>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="panel-card panel-pad note-card">
          <div class="section-title"><span class="bar"></span>关于演示数据</div>
          <el-alert
            type="info"
            :closable="false"
            show-icon
            title="AI 输出仅作辅助建议"
            description="简历内容必须由你提供并确认，系统不会虚构经历、技能、证书或量化成果。能力画像只展示你填写的自评数据。"
          />
          <p class="muted small">
            当前为五天 MVP 范围，仅包含文字模拟面试；电话/视频实时面试、企业端、教师端与招聘爬虫为后续迭代内容。
          </p>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
const features = [
  {
    path: '/career',
    title: 'AI 职业规划',
    desc: '结合专业、兴趣与目标岗位，生成方向建议与行动计划。',
    icon: 'Compass',
    bg: '#eef2ff',
    color: '#4f46e5',
  },
  {
    path: '/skills',
    title: '能力画像',
    desc: '录入技能自评，直观看到优势、短板与提升建议。',
    icon: 'DataAnalysis',
    bg: '#ecfeff',
    color: '#0891b2',
  },
  {
    path: '/resume',
    title: 'AI 智能简历',
    desc: '基于真实信息组织简历，支持编辑、保存与回读。',
    icon: 'Document',
    bg: '#f0fdf4',
    color: '#16a34a',
  },
  {
    path: '/interview',
    title: 'AI 模拟面试',
    desc: '生成针对性问题，逐题作答并获得结构化反馈。',
    icon: 'ChatDotRound',
    bg: '#fff7ed',
    color: '#ea580c',
  },
]

const steps = [
  { title: '先做职业规划', desc: '明确目标岗位与技能重点，避免盲目努力。' },
  { title: '再建能力画像', desc: '诚实录入技能自评，找到需要补齐的短板。' },
  { title: '生成并完善简历', desc: '按真实经历填写，生成后逐项核对再保存。' },
  { title: '进行模拟面试', desc: '围绕目标岗位练习，用反馈定位表达短板。' },
]
</script>

<style scoped>
.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  min-height: 280px;
  padding: 38px 42px;
  border-radius: 20px;
  background: linear-gradient(120deg, #1e1b4b 0%, #312e81 55%, #0e7490 100%);
  color: #fff;
  overflow: hidden;
  position: relative;
}

.hero-copy {
  position: relative;
  z-index: 2;
  max-width: 620px;
}

.hero-tag {
  display: inline-block;
  font-size: 12px;
  letter-spacing: 1px;
  color: #c7d2fe;
  border: 1px solid rgba(199, 210, 254, 0.4);
  border-radius: 999px;
  padding: 4px 12px;
  margin-bottom: 16px;
}

.hero h1 {
  margin: 0 0 14px;
  font-size: 34px;
  line-height: 1.3;
  font-weight: 750;
}

.hero p {
  margin: 0 0 24px;
  color: #c7d2fe;
  font-size: 14px;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.hero-art {
  position: relative;
  width: 300px;
  height: 200px;
  flex: 0 0 300px;
}

.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(2px);
}

.orb-1 {
  width: 180px;
  height: 180px;
  right: 10px;
  top: -30px;
  background: radial-gradient(circle at 30% 30%, rgba(129, 140, 248, 0.9), rgba(79, 70, 229, 0.15));
}

.orb-2 {
  width: 130px;
  height: 130px;
  right: 120px;
  bottom: -30px;
  background: radial-gradient(circle at 40% 40%, rgba(34, 211, 238, 0.85), rgba(8, 145, 178, 0.1));
}

.glass-card {
  position: absolute;
  right: 0;
  top: 30px;
  width: 250px;
  padding: 16px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.25);
  backdrop-filter: blur(10px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.25);
}

.glass-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  padding: 7px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.12);
}

.glass-row:last-child {
  border-bottom: none;
}

.glass-row b {
  margin-left: auto;
  color: #a5f3fc;
  font-weight: 600;
}

.glass-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.glass-dot.c1 { background: #a5b4fc; }
.glass-dot.c2 { background: #67e8f9; }
.glass-dot.c3 { background: #86efac; }

.feature-card {
  background: #fff;
  border: 1px solid #e8ebf2;
  border-radius: 16px;
  padding: 22px 20px;
  cursor: pointer;
  transition: all 0.2s ease;
  height: 100%;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(79, 70, 229, 0.12);
  border-color: #c7d2fe;
}

.feature-icon {
  width: 46px;
  height: 46px;
  border-radius: 13px;
  display: grid;
  place-items: center;
  margin-bottom: 14px;
}

.feature-card h3 {
  margin: 0 0 8px;
  font-size: 16px;
}

.feature-card p {
  margin: 0 0 14px;
  font-size: 13px;
  color: #6b7280;
  line-height: 1.65;
  min-height: 42px;
}

.feature-link {
  font-size: 13px;
  color: #4f46e5;
  font-weight: 600;
}

.note-card .small {
  margin-top: 14px;
  font-size: 12px;
  line-height: 1.7;
}

@media (max-width: 1000px) {
  .hero-art {
    display: none;
  }
  .hero {
    padding: 28px 24px;
  }
  .hero h1 {
    font-size: 26px;
  }
}
</style>
