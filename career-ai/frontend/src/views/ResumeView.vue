<template>
  <div>
    <div class="page-heading">
      <h2>AI 智能简历</h2>
      <p>基于你提供的真实信息组织简历，生成后可直接在页面编辑、保存并回读校验。</p>
    </div>

    <el-row :gutter="20">
      <el-col :xs="24" :md="10">
        <div class="panel-card panel-pad">
          <div class="section-title"><span class="bar"></span>填写真实信息</div>
          <el-alert
            type="warning"
            :closable="false"
            show-icon
            title="严禁虚构"
            description="请只填写你真实拥有的经历、技能与成果；缺失内容会标注“待补充”，不会由系统编造。"
            style="margin-bottom: 18px"
          />
          <el-form label-position="top" @submit.prevent>
            <el-form-item label="姓名">
              <el-input v-model="form.name" maxlength="50" placeholder="如：张同学" />
            </el-form-item>
            <el-form-item label="电话">
              <el-input v-model="form.phone" maxlength="50" placeholder="选填" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="form.email" maxlength="100" placeholder="选填" />
            </el-form-item>
            <el-form-item label="教育背景">
              <el-input v-model="form.education" maxlength="200" placeholder="如：某大学 人工智能 本科" />
            </el-form-item>
            <el-form-item label="目标岗位">
              <el-input v-model="form.target" maxlength="100" placeholder="如：算法工程师" />
            </el-form-item>
            <el-form-item label="技能">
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
            <el-form-item label="项目经历">
              <el-input
                v-model="form.projects"
                type="textarea"
                :rows="4"
                maxlength="2000"
                placeholder="请填写真实项目名称、本人职责、技术方案与结果"
              />
            </el-form-item>
            <el-button type="primary" :loading="generating" style="width: 100%" @click="generate">
              生成简历
            </el-button>
          </el-form>
        </div>
      </el-col>

      <el-col :xs="24" :md="14">
        <div v-if="result" class="panel-card panel-pad">
          <div class="preview-head">
            <div class="section-title" style="margin: 0"><span class="bar"></span>简历预览（可直接编辑）</div>
            <el-tag v-if="source === 'mock'" type="info" size="small" effect="plain">Mock 模式</el-tag>
          </div>

          <el-alert
            type="info"
            :closable="false"
            show-icon
            :title="result.notice"
            style="margin: 14px 0"
          />

          <el-input v-model="editedContent" type="textarea" :rows="16" class="resume-editor" />

          <el-collapse style="margin-top: 14px">
            <el-collapse-item title="按栏目查看结构化内容" name="sections">
              <div v-for="(lines, title) in result.sections" :key="title" class="section-item">
                <strong>{{ title }}</strong>
                <div v-for="(line, index) in lines" :key="index" class="muted">{{ line }}</div>
              </div>
            </el-collapse-item>
          </el-collapse>

          <div class="actions">
            <el-button type="primary" :loading="saving" @click="save">保存简历</el-button>
            <el-button v-if="savedId" @click="readBack">读取校验 #{{ savedId }}</el-button>
          </div>

          <div v-if="readData" class="readback">
            <strong>读取成功：{{ readData.title }}</strong>
            <div class="muted">保存于 {{ readData.created_at }}</div>
            <pre>{{ readData.content }}</pre>
          </div>
        </div>

        <el-empty v-else description="填写左侧信息后点击「生成简历」查看预览" :image-size="130" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { resumeApi } from '../api'

const skillOptions = [
  'Python', 'Java', 'C++', 'SQL', 'PyTorch', '机器学习', '深度学习',
  '数据分析', 'Git', 'Linux', 'Vue', '项目管理', '英语',
]

const form = ref({
  name: '',
  phone: '',
  email: '',
  education: '',
  target: '',
  skills: [],
  projects: '',
})

const generating = ref(false)
const saving = ref(false)
const result = ref(null)
const editedContent = ref('')
const source = ref('')
const savedId = ref(null)
const readData = ref(null)

async function generate() {
  if (!form.value.name.trim()) {
    ElMessage.warning('请填写姓名')
    return
  }
  generating.value = true
  try {
    const res = await resumeApi.generate(form.value)
    result.value = res.data
    editedContent.value = res.data.content
    source.value = res.headers['x-ai-source'] || ''
    savedId.value = null
    readData.value = null
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    generating.value = false
  }
}

async function save() {
  if (!result.value || !editedContent.value.trim()) {
    ElMessage.warning('请先生成简历')
    return
  }
  saving.value = true
  try {
    const res = await resumeApi.save({
      title: result.value.title,
      content: editedContent.value,
      sections: result.value.sections,
    })
    savedId.value = res.data.id
    ElMessage.success(`简历已保存，编号 #${res.data.id}`)
  } catch (error) {
    // 拦截器已统一提示
  } finally {
    saving.value = false
  }
}

async function readBack() {
  if (!savedId.value) return
  try {
    const res = await resumeApi.read(savedId.value)
    readData.value = res.data
  } catch (error) {
    // 拦截器已统一提示
  }
}
</script>

<style scoped>
.preview-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.resume-editor :deep(.el-textarea__inner) {
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  font-size: 13px;
  line-height: 1.8;
}

.section-item {
  padding: 6px 0;
  font-size: 13px;
  border-bottom: 1px dashed #eef0f5;
}

.section-item:last-child {
  border-bottom: none;
}

.actions {
  display: flex;
  gap: 10px;
  margin-top: 16px;
}

.readback {
  margin-top: 16px;
  padding: 14px 16px;
  border-radius: 12px;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  font-size: 13px;
}

.readback pre {
  margin: 10px 0 0;
  white-space: pre-wrap;
  font-family: inherit;
  line-height: 1.7;
  color: #374151;
}
</style>
