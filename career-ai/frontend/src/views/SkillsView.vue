<template>
  <div>
    <div class="page-heading">
      <h2>能力画像</h2>
      <p>为每项技能录入 0-100 的自评分，生成可视化画像与提升建议。图表只展示你填写的数据。</p>
    </div>

    <el-row :gutter="20">
      <el-col :xs="24" :md="10">
        <div class="panel-card panel-pad">
          <div class="section-title"><span class="bar"></span>技能自评</div>
          <el-alert
            type="info"
            :closable="false"
            show-icon
            title="以下为演示样例，请修改为你的真实自评"
            style="margin-bottom: 16px"
          />

          <div v-for="(item, index) in form.skills" :key="index" class="skill-row">
            <el-input v-model="item.name" placeholder="技能名称" class="skill-name" />
            <el-slider v-model="item.score" :min="0" :max="100" class="skill-slider" />
            <span class="skill-score">{{ item.score }}</span>
            <el-button type="danger" text circle @click="removeSkill(index)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>

          <el-button plain style="width: 100%; margin-top: 6px" @click="addSkill">
            + 添加技能
          </el-button>

          <el-form-item label="目标岗位（用于针对性建议）" style="margin-top: 18px">
            <el-input v-model="form.target" maxlength="100" placeholder="如：算法工程师" />
          </el-form-item>

          <el-button type="primary" :loading="loading" style="width: 100%" @click="submit">
            生成能力画像
          </el-button>
        </div>
      </el-col>

      <el-col :xs="24" :md="14">
        <div v-if="result" class="result-card">
          <div class="chart-head">
            <span class="badge">能力雷达图</span>
            <el-tag v-if="source === 'mock'" type="info" size="small" effect="plain">Mock 模式</el-tag>
          </div>
          <div ref="chartEl" class="radar-chart"></div>
          <el-alert type="info" :closable="false" :title="result.summary" style="margin-bottom: 18px" />

          <div class="grid">
            <div class="grid-block">
              <h4><span class="dot green"></span>优势技能</h4>
              <ul>
                <li v-for="(item, index) in result.strengths" :key="index">{{ item }}</li>
              </ul>
            </div>
            <div class="grid-block">
              <h4><span class="dot orange"></span>短板差距</h4>
              <ul>
                <li v-for="(item, index) in result.gaps" :key="index">{{ item }}</li>
              </ul>
            </div>
          </div>

          <div class="grid-block" style="margin-top: 4px">
            <h4><span class="dot blue"></span>提升建议</h4>
            <ul>
              <li v-for="(item, index) in result.suggestions" :key="index">{{ item }}</li>
            </ul>
          </div>
        </div>

        <el-empty v-else description="录入技能后点击「生成能力画像」查看图表与分析" :image-size="130" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import * as echarts from 'echarts/core'
import { RadarChart } from 'echarts/charts'
import { RadarComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { nextTick, onBeforeUnmount, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { skillsApi } from '../api'

echarts.use([RadarChart, RadarComponent, TooltipComponent, CanvasRenderer])

const form = ref({
  target: '',
  skills: [
    { name: 'Python', score: 75 },
    { name: '机器学习', score: 60 },
    { name: '深度学习', score: 45 },
    { name: '项目实践', score: 70 },
  ],
})

const loading = ref(false)
const result = ref(null)
const source = ref('')
const chartEl = ref(null)
let chart = null

function addSkill() {
  form.value.skills.push({ name: '', score: 50 })
}

function removeSkill(index) {
  form.value.skills.splice(index, 1)
}

function renderChart() {
  if (!chartEl.value || !result.value) return
  if (chart) {
    chart.dispose()
  }
  chart = echarts.init(chartEl.value)
  const pairs = form.value.skills.filter((item) => item.name.trim())
  chart.setOption({
    tooltip: { trigger: 'item' },
    radar: {
      indicator: pairs.map((item) => ({ name: item.name, max: 100 })),
      radius: '64%',
      center: ['50%', '52%'],
      axisName: { color: '#4b5563', fontSize: 12 },
      splitLine: { lineStyle: { color: '#e5e7eb' } },
      splitArea: { areaStyle: { color: ['#fafaff', '#f4f5fe'] } },
    },
    series: [
      {
        type: 'radar',
        symbolSize: 5,
        data: [
          {
            value: pairs.map((item) => item.score),
            name: '自评得分',
            areaStyle: { color: 'rgba(79, 70, 229, 0.22)' },
            lineStyle: { color: '#4f46e5', width: 2 },
            itemStyle: { color: '#4f46e5' },
          },
        ],
      },
    ],
  })
}

async function submit() {
  const valid = form.value.skills.filter((item) => item.name.trim())
  if (!valid.length) {
    ElMessage.warning('请至少添加一项技能')
    return
  }
  loading.value = true
  try {
    const res = await skillsApi.analyze({
      target: form.value.target,
      skills: valid.map((item) => ({ name: item.name.trim(), score: item.score })),
    })
    result.value = res.data
    source.value = res.headers['x-ai-source'] || ''
    await nextTick()
    renderChart()
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    loading.value = false
  }
}

function handleResize() {
  if (chart) chart.resize()
}

window.addEventListener('resize', handleResize)

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (chart) {
    chart.dispose()
    chart = null
  }
})
</script>

<style scoped>
.skill-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.skill-name {
  width: 130px;
  flex: 1 1 120px;
}

.skill-slider {
  flex: 1 1 120px;
  min-width: 100px;
}

.skill-score {
  width: 30px;
  text-align: center;
  font-weight: 650;
  color: #4f46e5;
}

.chart-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}

.badge {
  font-size: 12px;
  color: #4f46e5;
  background: #eef2ff;
  border-radius: 999px;
  padding: 4px 10px;
}

.radar-chart {
  width: 100%;
  height: 300px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 18px;
}

.grid-block {
  background: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  padding: 14px 16px;
}

.grid-block h4 {
  margin: 0 0 10px;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 7px;
}

.grid-block ul {
  margin: 0;
  padding-left: 18px;
  font-size: 13px;
  color: #4b5563;
  line-height: 1.8;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}

.dot.green { background: #34d399; }
.dot.orange { background: #fb923c; }
.dot.blue { background: #6366f1; }
</style>
