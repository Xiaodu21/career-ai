<template>
  <div>
    <div class="page-heading">
      <h2>AI 职业规划</h2>
      <p>填写专业背景、兴趣与目标岗位，生成方向建议、技能重点和可执行的行动计划。</p>
    </div>

    <el-row :gutter="20">
      <el-col :xs="24" :md="10">
        <div class="panel-card panel-pad">
          <div class="section-title"><span class="bar"></span>填写基本信息</div>
          <el-form label-position="top" @submit.prevent>
            <el-form-item label="专业">
              <el-input v-model="form.major" placeholder="如：人工智能" maxlength="100" />
            </el-form-item>
            <el-form-item label="年级">
              <el-select v-model="form.grade" placeholder="请选择" style="width: 100%">
                <el-option v-for="g in grades" :key="g" :label="g" :value="g" />
              </el-select>
            </el-form-item>
            <el-form-item label="兴趣方向">
              <el-input
                v-model="form.interests"
                type="textarea"
                :rows="2"
                maxlength="500"
                placeholder="如：计算机视觉、AIGC、自然语言处理"
              />
            </el-form-item>
            <el-form-item label="已掌握技能">
              <el-select
                v-model="form.skills"
                multiple
                filterable
                allow-create
                default-first-option
                placeholder="输入技能后按回车添加"
                style="width: 100%"
              >
                <el-option v-for="s in skillOptions" :key="s" :label="s" :value="s" />
              </el-select>
            </el-form-item>
            <el-form-item label="目标岗位">
              <el-input v-model="form.target" maxlength="100" placeholder="如：视觉算法工程师" />
            </el-form-item>
            <el-button type="primary" :loading="loading" style="width: 100%" @click="submit">
              生成职业规划
            </el-button>
          </el-form>
        </div>
      </el-col>

      <el-col :xs="24" :md="14">
        <div v-if="result" class="result-card">
          <div class="result-head">
            <div>
              <span class="badge">AI 分析结果</span>
              <h3>{{ result.direction }}</h3>
            </div>
            <el-tag v-if="source === 'mock'" type="info" size="small" effect="plain">Mock 模式</el-tag>
            <el-tag v-else type="success" size="small" effect="plain">真实模型</el-tag>
          </div>

          <div class="block">
            <h4>推荐岗位方向</h4>
            <div class="tag-list">
              <el-tag v-for="role in result.roles" :key="role" type="primary" effect="light" round>
                {{ role }}
              </el-tag>
            </div>
          </div>

          <div class="block">
            <h4>技能优先级</h4>
            <ol class="ordered">
              <li v-for="item in result.skill_priorities" :key="item">{{ item }}</li>
            </ol>
          </div>

          <div class="block">
            <h4>行动路线图</h4>
            <el-timeline>
              <el-timeline-item
                v-for="(item, index) in result.roadmap"
                :key="index"
                :type="index === 0 ? 'primary' : ''"
              >
                {{ item }}
              </el-timeline-item>
            </el-timeline>
          </div>

          <el-alert type="warning" :closable="false" show-icon title="行动建议" :description="result.advice" />
        </div>

        <el-empty v-else description="填写左侧信息后点击「生成职业规划」查看结果" :image-size="130" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { careerApi } from '../api'

const grades = ['大一', '大二', '大三', '大四', '研一', '研二', '研三', '其他']
const skillOptions = [
  'Python', 'Java', 'C++', 'JavaScript', 'PyTorch', 'TensorFlow', 'SQL',
  '机器学习', '深度学习', '数据结构', '算法', 'Git', 'Linux', 'Vue', 'React',
  '项目管理', '英语', '数据分析',
]

const form = ref({ major: '', grade: '大三', interests: '', skills: [], target: '' })
const loading = ref(false)
const result = ref(null)
const source = ref('')

async function submit() {
  if (!form.value.major.trim()) {
    ElMessage.warning('请填写专业')
    return
  }
  if (!form.value.target.trim()) {
    ElMessage.warning('请填写目标岗位')
    return
  }
  loading.value = true
  try {
    const res = await careerApi.plan(form.value)
    result.value = res.data
    source.value = res.headers['x-ai-source'] || ''
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.result-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
}

.badge {
  display: inline-block;
  font-size: 11px;
  color: #4f46e5;
  background: #eef2ff;
  border-radius: 999px;
  padding: 3px 10px;
  margin-bottom: 10px;
}

.result-head h3 {
  margin: 0;
  font-size: 17px;
  line-height: 1.6;
  font-weight: 650;
}

.block {
  margin: 18px 0;
}

.block h4 {
  margin: 0 0 10px;
  font-size: 14px;
  color: #374151;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.ordered {
  margin: 0;
  padding-left: 22px;
  color: #374151;
  font-size: 14px;
  line-height: 1.9;
}
</style>
