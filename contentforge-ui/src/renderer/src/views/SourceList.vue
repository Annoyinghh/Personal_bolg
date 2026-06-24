<template>
  <div>
    <n-h2>素材库</n-h2>
    <n-space justify="space-between" style="margin-bottom: 16px">
      <n-input
        v-model:value="searchQuery"
        placeholder="搜索素材..."
        clearable
        style="width: 300px"
        @update:value="handleSearch"
      />
      <n-button type="primary" @click="$router.push('/generate')">新建内容</n-button>
    </n-space>
    <n-data-table :columns="columns" :data="sources" :loading="loading" :bordered="false" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { NH2, NSpace, NInput, NButton, NDataTable, NPopconfirm, useMessage } from 'naive-ui'
import { useSourcesStore } from '../stores/sources'
import type { Source } from '../types'

const router = useRouter()
const message = useMessage()
const store = useSourcesStore()
const sources = computed(() => store.sources)
const loading = computed(() => store.loading)

const searchQuery = ref('')
let searchTimer: any = null

function handleSearch(value: string) {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    if (value.trim()) {
      store.searchSources(value.trim())
    } else {
      store.fetchSources()
    }
  }, 300)
}

const columns = [
  { title: '标题', key: 'title', ellipsis: { tooltip: true } },
  { title: '类型', key: 'type', width: 80 },
  { title: '状态', key: 'status', width: 100 },
  {
    title: '操作', key: 'actions', width: 160,
    render(row: Source) {
      return h(NSpace, null, {
        default: () => [
          h(NButton, {
            size: 'small', quaternary: true,
            onClick: () => router.push(`/sources/${row.id}`),
          }, { default: () => '查看' }),
          h(NButton, {
            size: 'small', quaternary: true,
            onClick: () => router.push(`/compare/${row.id}`),
          }, { default: () => '对比' }),
          h(NPopconfirm, {
            onPositiveClick: async () => {
              await store.deleteSource(row.id)
              message.success('已删除')
            },
          }, {
            trigger: () => h(NButton, { size: 'small', quaternary: true, type: 'error' }, { default: () => '删除' }),
            default: () => '确定删除此素材？',
          }),
        ],
      })
    },
  },
]

onMounted(() => store.fetchSources())
</script>
