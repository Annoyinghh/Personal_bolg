<template>
  <div v-if="loading">
    <n-spin size="large" />
  </div>
  <div v-else>
    <n-h2>
      内容对比
      <n-button quaternary size="small" @click="$router.back()" style="margin-left: 8px">返回</n-button>
    </n-h2>

    <n-grid :cols="contents.length" :x-gap="16" responsive="screen">
      <n-gi v-for="content in contents" :key="content.id">
        <n-card :title="platformLabel(content.platform)" size="small">
          <template #header-extra>
            <n-tag :type="qaType(content.qa_score)" size="small">
              {{ content.qa_score }}分
            </n-tag>
          </template>

          <n-text strong>{{ content.title }}</n-text>
          <n-divider style="margin: 8px 0" />
          <div style="font-size: 13px; line-height: 1.6; white-space: pre-wrap">{{ content.body }}</div>

          <n-divider style="margin: 8px 0" />
          <n-text depth="3" style="font-size: 12px">备选标题：</n-text>
          <div v-for="(t, i) in parseJSON(content.title_candidates)" :key="i" style="font-size: 12px; color: #999">
            {{ i + 1 }}. {{ t }}
          </div>
        </n-card>
      </n-gi>
    </n-grid>
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  NH2, NGrid, NGi, NCard, NTag, NText, NDivider, NButton, NSpin,
} from 'naive-ui'
import { useSourcesStore } from '../stores/sources'

const route = useRoute()
const store = useSourcesStore()

const contents = computed(() => store.currentContents)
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

onMounted(() => {
  const id = route.params.id as string
  store.fetchSourceById(id)
})
</script>
