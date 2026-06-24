<template>
  <div v-if="loading">
    <n-spin size="large" />
  </div>
  <div v-else-if="source">
    <n-h2>{{ source.title }}</n-h2>
    <n-tag :type="source.status === 'extracted' ? 'success' : 'default'" size="small">
      {{ source.type }} · {{ source.status }}
    </n-tag>

    <!-- Extraction -->
    <n-card title="信息提炼" style="margin-top: 16px" v-if="extraction">
      <n-descriptions bordered :column="1" label-placement="left" size="small">
        <n-descriptions-item label="框架">{{ extraction.framework }}</n-descriptions-item>
        <n-descriptions-item label="一句话总结">{{ extraction.one_line_summary }}</n-descriptions-item>
        <n-descriptions-item label="关键要点">
          <div v-for="(point, i) in parseJSON(extraction.key_points)" :key="i">· {{ point }}</div>
        </n-descriptions-item>
      </n-descriptions>
    </n-card>

    <!-- Platform Contents -->
    <n-h3 style="margin-top: 24px">平台内容</n-h3>
    <n-tabs type="card">
      <n-tab-pane v-for="content in contents" :key="content.id" :name="content.platform" :tab="platformLabel(content.platform)">
        <n-card>
          <template #header>
            <n-space align="center">
              <span>{{ content.title }}</span>
              <n-tag :type="qaType(content.qa_score)" size="small">质检 {{ content.qa_score }}</n-tag>
            </n-space>
          </template>

          <!-- 备选标题 -->
          <div v-if="parseJSON(content.title_candidates).length" style="margin-bottom: 12px">
            <n-text strong>备选标题</n-text>
            <div v-for="(t, i) in parseJSON(content.title_candidates)" :key="i" class="title-item">
              <n-text>{{ i + 1 }}. {{ t }}</n-text>
            </div>
          </div>

          <n-divider v-if="parseJSON(content.title_candidates).length" style="margin: 8px 0" />

          <!-- 正文 -->
          <n-space justify="space-between" align="center">
            <n-text strong>正文内容</n-text>
            <n-button size="tiny" @click="copy(content.body)">复制正文</n-button>
          </n-space>
          <div class="content-box">{{ content.body }}</div>

          <!-- 配图提示词 -->
          <div v-if="getImagePrompts(content).length" style="margin-top: 16px">
            <n-divider />
            <n-text strong>配图提示词</n-text>
            <n-text depth="3" style="margin-left: 8px; font-size: 12px">复制到 Midjourney / SD 生图</n-text>
            <div v-for="(p, i) in getImagePrompts(content)" :key="i" class="prompt-box">
              <n-space justify="space-between" align="center">
                <n-text depth="3" style="font-size: 12px">Prompt {{ i + 1 }}</n-text>
                <n-button size="tiny" @click="copy(p)">复制</n-button>
              </n-space>
              <div class="prompt-text">{{ p }}</div>
            </div>
          </div>

          <!-- 引流话术 -->
          <div v-if="getCtaVariants(content).length" style="margin-top: 16px">
            <n-divider />
            <n-text strong>引流话术</n-text>
            <div v-for="(cta, i) in getCtaVariants(content)" :key="i" class="cta-box">
              <n-space justify="space-between" align="center">
                <n-tag size="small">{{ cta.type }}</n-tag>
                <n-button size="tiny" @click="copy(cta.text)">复制</n-button>
              </n-space>
              <div class="cta-text">{{ cta.text }}</div>
            </div>
          </div>
        </n-card>
      </n-tab-pane>
    </n-tabs>
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  NH2, NH3, NTag, NCard, NDescriptions, NDescriptionsItem, NTabs, NTabPane,
  NInput, NDivider, NText, NSpace, NButton, NSpin, useMessage,
} from 'naive-ui'
import { useSourcesStore } from '../stores/sources'
import { useGenerationStore } from '../stores/generation'
import type { GeneratedContent } from '../types'

const route = useRoute()
const message = useMessage()
const store = useSourcesStore()
const genStore = useGenerationStore()

const source = computed(() => store.currentSource)
const extraction = computed(() => store.currentExtraction)
const contents = computed(() => {
  const order = ['xiaohongshu', 'weibo', 'douyin', 'wechat', 'bilibili']
  return [...store.currentContents].sort((a, b) => order.indexOf(a.platform) - order.indexOf(b.platform))
})
const loading = computed(() => store.loading)

const platformLabels: Record<string, string> = {
  xiaohongshu: '小红书', douyin: '抖音', wechat: '公众号',
  bilibili: 'B站', weibo: '微博',
}

function platformLabel(p: string) { return platformLabels[p] || p }

function qaType(score: number) {
  if (score >= 85) return 'success'
  if (score >= 70) return 'warning'
  return 'error'
}

function parseJSON(str: string) {
  try { return JSON.parse(str) } catch { return [] }
}

function getImagePrompts(content: any): string[] {
  if (!content.image_prompts) return []
  if (Array.isArray(content.image_prompts)) return content.image_prompts
  try { return JSON.parse(content.image_prompts) } catch { return [] }
}

function getCtaVariants(content: any): Array<{type: string, text: string}> {
  if (!content.cta_variants) return []
  if (Array.isArray(content.cta_variants)) return content.cta_variants
  try { return JSON.parse(content.cta_variants) } catch { return [] }
}

async function copy(text: string) {
  try {
    await navigator.clipboard.writeText(text)
    message.success('已复制到剪贴板')
  } catch {
    message.error('复制失败')
  }
}

async function handleExportWechat(contentId: string) {
  try {
    const path = `contentforge-wechat-${Date.now()}.html`
    await genStore.exportWechat(contentId, path)
    message.success('微信HTML已导出')
  } catch (e: any) {
    message.error(e.message)
  }
}

async function handleExportDouyin(contentId: string) {
  try {
    const path = `contentforge-douyin-${Date.now()}.md`
    await genStore.exportDouyin(contentId, path)
    message.success('抖音脚本已导出')
  } catch (e: any) {
    message.error(e.message)
  }
}

onMounted(() => {
  const id = route.params.id as string
  store.fetchSourceById(id)
})
</script>

<style scoped>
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
