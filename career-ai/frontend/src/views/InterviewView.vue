<template>
  <div>
    <div class="page-heading">
      <h2>AI 模拟面试</h2>
      <p>选择岗位与难度生成问题，逐题作答后获得结构化反馈。当前为文字模拟面试。</p>
    </div>

    <!-- 未开始：面试设置 -->
    <template v-if="!interviewId">
      <div class="panel-card panel-pad setup-card">
        <div class="section-title"><span class="bar"></span>面试设置</div>
        <el-form label-position="top" @submit.prevent>
          <el-form-item label="目标岗位">
            <el-input v-model="setup.target" maxlength="100" placeholder="如：算法工程师" />
          </el-form-item>
          <el-row :gutter="16">
            <el-col :xs="24" :sm="12">
              <el-form-item label="难度">
                <el-select v-model="setup.level" style="width: 100%">
                  <el-option v-for="level in levels" :key="level" :label="level" :value="level" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :xs="24" :sm="12">
              <el-form-item label="题目数量">
                <el-input-number v-model="setup.count" :min="1" :max="20" style="width: 100%" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-alert
            type="info"
            :closable="false"
            show-icon
            title="尽量贴近真实面试"
            description="问题包含专业深度题与通用行为题；反馈为辅助建议，请以真实面试官评价为准。"
            style="margin-bottom: 18px"
          />
          <el-button type="primary" :loading="loading" @click="startInterview">开始模拟面试</el-button>
        </el-form>
      </div>
    </template>

    <!-- 进行中 -->
    <template v-else-if="!finished">
      <div class="panel-card panel-pad">
        <div class="progress-head">
          <el-progress type="circle" :percentage="progress" :width="56" />
          <div>
            <strong>第 {{ current + 1 }} / {{ questions.length }} 题</strong>
            <div class="muted">请认真作答，提交后查看反馈再进入下一题</div>
          </div>
        </div>

        <div class="question-box">
          <span class="q-index">Q{{ current + 1 }}</span>
          <span class="q-text">{{ questions[current] }}</span>
        </div>

        <el-input
          v-model="answerText"
          type="textarea"
          :rows="6"
          maxlength="2000"
          show-word-limit
          placeholder="请输入你的回答（建议 150 字以上，按“背景-职责-做法-结果”组织）"
        />

        <div class="answer-actions">
          <el-button
            type="primary"
            :loading="loading"
            :disabled="!answerText.trim() || !!feedback"
            @click="submitAnswer"
          >
            提交回答
          </el-button>
        </div>

        <div v-if="feedback" class="feedback">
          <div class="score-col">
            <el-progress
              type="circle"
              :percentage="feedback.score"
              :width="86"
              :color="scoreColor(feedback.score)"
            />
            <span class="muted">本题得分</span>
          </div>
          <div class="feedback-body">
            <h4>回答亮点</h4>
            <ul><li v-for="(item, index) in feedback.strengths" :key="index">{{ item }}</li></ul>
            <h4>改进建议</h4>
            <ul><li v-for="(item, index) in feedback.improvements" :key="index">{{ item }}</li></ul>
            <h4>参考答案思路</h4>
            <div class="sample">{{ feedback.sample_answer }}</div>
            <el-alert type="success" :closable="false" :title="feedback.overall" style="margin-top: 12px" />
          </div>
        </div>

        <div v-if="feedback" class="answer-actions">
          <el-button type="primary" @click="nextQuestion">
            {{ current + 1 >= questions.length ? '完成面试' : '下一题' }}
          </el-button>
        </div>
      </div>
    </template>

    <!-- 结束：总结 -->
    <template v-else>
      <div class="panel-card panel-pad summary-card">
        <div class="summary-head">
          <div>
            <div class="section-title" style="margin: 0"><span class="bar"></span>面试完成</div>
            <p class="muted">以下为本次练习记录，可用于复盘表达与内容短板。</p>
          </div>
          <el-tag type="success" effect="light" round>平均分 {{ averageScore }} 分</el-tag>
        </div>

        <div v-for="(item, index) in results" :key="index" class="result-item">
          <div class="result-q">
            <span class="q-index">Q{{ index + 1 }}</span>
            <span>{{ item.question }}</span>
            <el-tag :type="item.score >= 80 ? 'success' : 'warning'" effect="plain" round>
              {{ item.score }} 分
            </el-tag>
          </div>
          <div class="muted small">你的回答：{{ item.answer }}</div>
          <div class="muted small">主要改进：{{ item.improvements[0] }}</div>
        </div>

        <el-button type="primary" style="margin-top: 20px" @click="reset">再练一次</el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { interviewApi } from '../api'

const levels = ['初级', '中级', '高级']
const setup = ref({ target: '', level: '初级', count: 5 })

const interviewId = ref(null)
const questions = ref([])
const current = ref(0)
const answerText = ref('')
const feedback = ref(null)
const results = ref([])
const finished = ref(false)
const loading = ref(false)

const progress = computed(() =>
  questions.value.length ? Math.round(((current.value + 1) / questions.value.length) * 100) : 0,
)

const averageScore = computed(() => {
  if (!results.value.length) return 0
  const total = results.value.reduce((sum, item) => sum + item.score, 0)
  return Math.round(total / results.value.length)
})

function scoreColor(score) {
  if (score >= 85) return '#16a34a'
  if (score >= 70) return '#4f46e5'
  if (score >= 60) return '#f59e0b'
  return '#ef4444'
}

async function startInterview() {
  if (!setup.value.target.trim()) {
    ElMessage.warning('请填写目标岗位')
    return
  }
  loading.value = true
  try {
    const res = await interviewApi.start(setup.value)
    interviewId.value = res.data.interview_id
    questions.value = res.data.questions
    current.value = 0
    answerText.value = ''
    feedback.value = null
    results.value = []
    finished.value = false
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    loading.value = false
  }
}

async function submitAnswer() {
  loading.value = true
  try {
    const question = questions.value[current.value]
    const res = await interviewApi.answer({
      interview_id: interviewId.value,
      question,
      answer: answerText.value,
    })
    feedback.value = res.data
    results.value.push({
      question,
      answer: answerText.value,
      score: res.data.score,
      improvements: res.data.improvements,
    })
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    loading.value = false
  }
}

function nextQuestion() {
  if (current.value + 1 >= questions.value.length) {
    finished.value = true
    return
  }
  current.value += 1
  answerText.value = ''
  feedback.value = null
}

function reset() {
  interviewId.value = null
  questions.value = []
  current.value = 0
  answerText.value = ''
  feedback.value = null
  results.value = []
  finished.value = false
}
</script>

<style scoped>
.setup-card {
  max-width: 640px;
}

.progress-head {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
  padding-bottom: 18px;
  border-bottom: 1px solid #eef0f5;
}

.progress-head strong {
  font-size: 16px;
}

.question-box {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  padding: 18px 20px;
  border-radius: 14px;
  background: linear-gradient(135deg, #eef2ff, #ecfeff);
  border: 1px solid #e0e7ff;
  margin-bottom: 16px;
}

.q-index {
  flex: 0 0 auto;
  font-size: 13px;
  font-weight: 700;
  color: #4f46e5;
  background: #fff;
  border-radius: 8px;
  padding: 3px 8px;
}

.q-text {
  font-size: 15px;
  line-height: 1.7;
  font-weight: 550;
}

.answer-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 14px;
}

.feedback {
  display: flex;
  gap: 22px;
  margin-top: 22px;
  padding: 20px;
  border-radius: 14px;
  background: #fafaff;
  border: 1px solid #e6e4fb;
}

.score-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  flex: 0 0 110px;
}

.feedback-body {
  flex: 1;
  min-width: 0;
}

.feedback-body h4 {
  margin: 14px 0 6px;
  font-size: 14px;
}

.feedback-body h4:first-child {
  margin-top: 0;
}

.feedback-body ul {
  margin: 0;
  padding-left: 18px;
  font-size: 13px;
  color: #4b5563;
  line-height: 1.8;
}

.sample {
  white-space: pre-wrap;
  background: #fff;
  border: 1px solid #eef0f5;
  border-radius: 10px;
  padding: 12px 14px;
  font-size: 13px;
  line-height: 1.8;
  color: #4b5563;
}

.summary-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 20px;
}

.result-item {
  border: 1px solid #eef0f5;
  border-radius: 12px;
  padding: 14px 16px;
  margin-bottom: 12px;
}

.result-q {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 550;
  margin-bottom: 8px;
}

.result-q .el-tag {
  margin-left: auto;
  flex: 0 0 auto;
}

.small {
  font-size: 12px;
  line-height: 1.7;
}

@media (max-width: 700px) {
  .feedback {
    flex-direction: column;
  }
}
</style>
