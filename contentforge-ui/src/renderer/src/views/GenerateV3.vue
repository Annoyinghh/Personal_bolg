<template>
  <div class="generate-v3">
    <n-h2>内容生成</n-h2>
    <n-text depth="3">输入素材，AI 生成直发级内容 + 配图提示词 + 引流话术</n-text>

    <n-divider />

    <n-form label-placement="top">
      <n-form-item label="标题">
        <n-input v-model:value="form.title" placeholder="输入素材标题" :disabled="generating" />
      </n-form-item>

      <n-form-item label="原始素材">
        <n-input
          v-model:value="form.text"
          type="textarea"
          placeholder="粘贴你的原始素材..."
          :autosize="{ minRows: 8, maxRows: 20 }"
          :disabled="generating"
        />
      </n-form-item>

      <n-form-item label="目标平台">
        <n-checkbox-group v-model:value="form.platforms">
          <n-space>
            <n-checkbox value="xiaohongshu" :disabled="generating">小红书</n-checkbox>
            <n-checkbox value="weibo" :disabled="generating">微博</n-checkbox>
            <n-checkbox value="douyin" :disabled="generating">抖音</n-checkbox>
          </n-space>
        </n-checkbox-group>
      </n-form-item>

      <!-- 高转化引流模式 -->
      <n-collapse style="margin-bottom: 16px">
        <n-collapse-item title="高转化引流模式" name="lead-gen">
          <template #header-extra>
            <n-switch v-model:value="leadGen.enabled" size="small" @click.stop />
          </template>
          <div v-if="leadGen.enabled">
            <n-form-item label="目标人群">
              <n-input v-model:value="leadGen.userPersona.target" placeholder="如：25-35岁职场女性" :disabled="generating" />
            </n-form-item>
            <n-form-item label="场景">
              <n-input v-model:value="leadGen.userPersona.scenario" placeholder="如：清明节短途游" :disabled="generating" />
            </n-form-item>
            <n-form-item label="痛点">
              <n-input v-model:value="leadGen.userPersona.pain_points" placeholder="如：不想做攻略、怕踩坑" :disabled="generating" />
            </n-form-item>
            <n-form-item label="高转化词库">
              <n-dynamic-tags v-model:value="leadGen.conversionKeywords" :disabled="generating" />
            </n-form-item>
            <n-form-item label="引流诱饵">
              <n-input v-model:value="leadGen.leadMagnet" placeholder="如：贵阳吃喝玩乐避坑地图PDF" :disabled="generating" />
            </n-form-item>
          </div>
        </n-collapse-item>
      </n-collapse>

      <n-form-item>
        <n-button type="primary" size="large" :loading="generating" :disabled="!canSubmit" @click="handleGenerate">
          {{ generating ? 'AI 生成中（约10-30秒）...' : '生成内容' }}
        </n-button>
      </n-form-item>
    </n-form>

    <!-- 结果区 -->
    <div v-if="result">
      <n-divider />
      <n-tabs type="line" animated>
        <n-tab-pane v-for="platform in form.platforms" :key="platform" :name="platform" :tab="platformName(platform)">
          <n-card :title="platformName(platform)" size="small">
            <template #header-extra>
              <n-tag :type="qaTag(platform)" size="small">{{ qaScore(platform) }}分</n-tag>
            </template>

            <!-- 标题 -->
            <div v-if="getTitles(platform).length" class="section">
              <n-text strong>备选标题</n-text>
              <div v-for="(t, i) in getTitles(platform)" :key="i" class="title-item">
                <n-text v-html="highlightKeywords(`${i + 1}. ${t}`)" />
              </div>
            </div>

            <n-divider v-if="getTitles(platform).length" style="margin: 8px 0" />

            <!-- 正文 -->
            <div class="section">
              <n-space justify="space-between" align="center">
                <n-text strong>正文内容</n-text>
                <n-button size="tiny" @click="copy(getBody(platform))">复制正文</n-button>
              </n-space>
              <div class="content-box" v-html="highlightKeywords(getBody(platform))"></div>
            </div>

            <!-- 自检 -->
            <n-divider style="margin: 8px 0" />
            <n-alert :type="qaTag(platform)" :title="`自检 ${qaScore(platform)}分`" style="margin-bottom: 12px">
              {{ qaSummary(platform) }}
            </n-alert>

            <!-- 埋词报告 -->
            <n-alert v-if="getCheckReport(platform)" :type="checkReportType(platform)"
                     :title="`关键词埋词 ${getCheckReport(platform).keyword_hit_rate}`" style="margin-bottom: 12px">
              <div v-if="getCheckReport(platform).missing_keywords.length">
                未覆盖词：
                <n-tag v-for="kw in getCheckReport(platform).missing_keywords" :key="kw" size="small" type="error" style="margin: 2px">{{ kw }}</n-tag>
              </div>
              <div v-else>所有高转化词已全部覆盖 ✅</div>
            </n-alert>

            <!-- 配图提示词 -->
            <div v-if="getImagePrompts(platform).length" class="section">
              <n-divider />
              <n-text strong>配图提示词</n-text>
              <n-text depth="3" style="margin-left: 8px; font-size: 12px">复制到 Midjourney / SD 生图</n-text>
              <div v-for="(p, i) in getImagePrompts(platform)" :key="i" class="prompt-box">
                <n-space justify="space-between" align="center">
                  <n-text depth="3" style="font-size: 12px">Prompt {{ i + 1 }}</n-text>
                  <n-button size="tiny" @click="copy(p)">复制</n-button>
                </n-space>
                <div class="prompt-text">{{ p }}</div>
              </div>
            </div>

            <!-- 引流话术实验室 -->
            <div v-if="getCtaVariants(platform).length" class="section">
              <n-divider />
              <n-text strong>引流话术实验室</n-text>
              <n-text depth="3" style="margin-left: 8px; font-size: 12px">选择最佳话术</n-text>
              <div v-for="(cta, i) in getCtaVariants(platform)" :key="i" class="cta-box">
                <n-space justify="space-between" align="center">
                  <n-tag size="small" :type="ctaTagType(cta.type)">{{ cta.type }}</n-tag>
                  <n-button size="tiny" @click="copy(cta.text)">复制</n-button>
                </n-space>
                <div class="cta-text">{{ cta.text }}</div>
              </div>
            </div>
          </n-card>
        </n-tab-pane>
      </n-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import {
  NH2, NForm, NFormItem, NInput, NCheckboxGroup, NCheckbox,
  NSpace, NButton, NText, NDivider, NTabs, NTabPane, NCard,
  NTag, NAlert, NCollapse, NCollapseItem, NSwitch, NDynamicTags,
  useMessage,
} from 'naive-ui'
import { useGenerationStore } from '../stores/generation'

const message = useMessage()
const genStore = useGenerationStore()

const form = ref({
  title: '',
  text: '',
  platforms: ['xiaohongshu', 'weibo'] as string[],
})

const leadGen = ref({
  enabled: false,
  userPersona: { target: '', scenario: '', pain_points: '' },
  conversionKeywords: [] as string[],
  leadMagnet: '',
})

const generating = ref(false)
const result = ref<any>(null)

const canSubmit = computed(() =>
  form.value.title.trim() && form.value.text.trim() && form.value.platforms.length > 0
)

const activeKeywords = computed(() =>
  leadGen.value.enabled ? leadGen.value.conversionKeywords : []
)

function platformName(p: string) {
  return { xiaohongshu: '小红书', weibo: '微博', douyin: '抖音' }[p] || p
}

function getContent(platform: string) {
  if (!result.value?.contents) return null
  const c = result.value.contents[platform]
  if (!c) return null
  return typeof c === 'object' ? c : null
}

function getBody(platform: string) {
  return getContent(platform)?.body || ''
}

function getTitles(platform: string): string[] {
  const c = getContent(platform)
  if (!c?.title_candidates) return []
  if (Array.isArray(c.title_candidates)) return c.title_candidates
  try { return JSON.parse(c.title_candidates) } catch { return [] }
}

function getImagePrompts(platform: string): string[] {
  const c = getContent(platform)
  if (!c?.image_prompts) return []
  if (Array.isArray(c.image_prompts)) return c.image_prompts
  try { return JSON.parse(c.image_prompts) } catch { return [] }
}

function getCtaVariants(platform: string): Array<{type: string, text: string}> {
  const c = getContent(platform)
  if (!c?.cta_variants) return []
  if (Array.isArray(c.cta_variants)) return c.cta_variants
  try { return JSON.parse(c.cta_variants) } catch { return [] }
}

function getCheckReport(platform: string) {
  return getContent(platform)?.check_report || null
}

function checkReportType(platform: string) {
  const report = getCheckReport(platform)
  if (!report) return 'default'
  return report.missing_keywords.length === 0 ? 'success' : 'warning'
}

function qaScore(platform: string) { return getContent(platform)?.qa_score ?? 0 }
function qaTag(platform: string) {
  const s = qaScore(platform)
  return s >= 85 ? 'success' : s >= 70 ? 'warning' : 'error'
}
function qaSummary(platform: string) {
  const items = getContent(platform)?.qa_report?.items || []
  const passed = items.filter((i: any) => i.passed).length
  return `${passed}/${items.length} 项通过`
}

function ctaTagType(type: string) {
  const map: Record<string, string> = {
    '评论导向': 'info', '私信导向': 'success',
    '粉丝群导向': 'warning', '主页导向': 'default',
  }
  return map[type] || 'default'
}

function highlightKeywords(text: string): string {
  if (!activeKeywords.value.length || !text) return text
  let result = text
  for (const kw of activeKeywords.value) {
    const escaped = kw.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    result = result.replace(
      new RegExp(escaped, 'g'),
      `<mark style="background:#f0a020;color:#000;border-radius:2px;padding:0 2px">${kw}</mark>`
    )
  }
  return result
}

async function handleGenerate() {
  generating.value = true
  try {
    const params: any = {
      title: form.value.title,
      text: form.value.text,
      platforms: form.value.platforms,
      framework: '5W2H',
    }
    if (leadGen.value.enabled) {
      params.lead_gen_mode = {
        enabled: true,
        user_persona: leadGen.value.userPersona,
        conversion_keywords: leadGen.value.conversionKeywords,
        lead_magnet: leadGen.value.leadMagnet,
      }
    }
    result.value = await genStore.generate(params)
    message.success('生成完成！可直接复制发布')
  } catch {
    message.error(genStore.error || '生成失败')
  } finally {
    generating.value = false
  }
}

async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    message.success('已复制到剪贴板')
  } catch {
    message.error('复制失败')
  }
}
</script>

<style scoped>
.generate-v3 { max-width: 1000px; margin: 0 auto; color: #fff; }
.section { margin-bottom: 8px; }
.title-item { padding: 4px 0; font-size: 14px; color: #e0e0e0; }
.content-box {
  background: #18181c; border: 1px solid #2c2c2c; border-radius: 8px;
  padding: 16px; white-space: pre-wrap; line-height: 1.8; color: #e0e0e0;
  font-size: 14px; margin-top: 8px;
}
.prompt-box {
  background: #1a1a2e; border: 1px solid #2a2a3e; border-radius: 6px;
  padding: 12px; margin-top: 8px;
}
.prompt-text {
  font-family: 'Courier New', monospace; font-size: 13px; color: #a0a0c0;
  margin-top: 6px; word-break: break-all; line-height: 1.5;
}
.cta-box {
  background: #1a2332; border: 1px solid #2a3a4e; border-radius: 6px;
  padding: 12px; margin-top: 8px;
}
.cta-text {
  font-size: 14px; color: #c0d0e0; margin-top: 6px; line-height: 1.6;
}
</style>
