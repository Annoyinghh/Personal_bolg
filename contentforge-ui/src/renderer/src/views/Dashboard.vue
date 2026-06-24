<template>
  <div>
    <n-h2>仪表盘</n-h2>
    <n-grid :cols="4" :x-gap="16" :y-gap="16">
      <n-gi>
        <n-card>
          <n-statistic label="素材总数" :value="stats.total_sources" />
        </n-card>
      </n-gi>
      <n-gi>
        <n-card>
          <n-statistic label="内容总数" :value="stats.total_contents" />
        </n-card>
      </n-gi>
      <n-gi>
        <n-card>
          <n-statistic label="平台覆盖">
            {{ Object.keys(stats.by_platform).length }} / 5
          </n-statistic>
        </n-card>
      </n-gi>
      <n-gi>
        <n-card>
          <n-button type="primary" size="large" block @click="$router.push('/generate')">
            开始创作
          </n-button>
        </n-card>
      </n-gi>
    </n-grid>

    <n-h3 style="margin-top: 24px">各平台内容数</n-h3>
    <n-grid :cols="5" :x-gap="12">
      <n-gi v-for="(count, platform) in stats.by_platform" :key="platform">
        <n-card size="small">
          <div style="text-align: center">
            <div style="font-size: 12px; color: #999">{{ platformLabel(platform) }}</div>
            <div style="font-size: 24px; font-weight: 700; color: #63e2b7">{{ count }}</div>
          </div>
        </n-card>
      </n-gi>
    </n-grid>

    <n-h3 style="margin-top: 24px">最近素材</n-h3>
    <n-data-table :columns="sourceColumns" :data="sources" :bordered="false" size="small" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed, ref, h } from 'vue'
import { useRouter } from 'vue-router'
import {
  NH2, NH3, NGrid, NGi, NCard, NStatistic, NButton, NDataTable,
} from 'naive-ui'
import { useStatsStore } from '../stores/stats'
import { useSourcesStore } from '../stores/sources'
import type { Source } from '../types'

const router = useRouter()
const statsStore = useStatsStore()
const sourcesStore = useSourcesStore()
const stats = computed(() => statsStore.stats)
const sources = computed(() => sourcesStore.sources.slice(0, 10))

const platformLabels: Record<string, string> = {
  xiaohongshu: '小红书', douyin: '抖音', wechat: '公众号',
  bilibili: 'B站', weibo: '微博',
}

function platformLabel(p: string) {
  return platformLabels[p] || p
}

const sourceColumns = [
  { title: '标题', key: 'title', ellipsis: { tooltip: true } },
  { title: '类型', key: 'type', width: 80 },
  { title: '状态', key: 'status', width: 80 },
  {
    title: '操作', key: 'actions', width: 120,
    render(row: Source) {
      return h(NButton, {
        size: 'small', quaternary: true,
        onClick: () => router.push(`/sources/${row.id}`),
      }, { default: () => '查看' })
    },
  },
]

onMounted(async () => {
  try {
    await Promise.all([statsStore.fetchStats(), sourcesStore.fetchSources()])
  } catch (e) {
    console.error('Dashboard fetch failed:', e)
  }
})
</script>
