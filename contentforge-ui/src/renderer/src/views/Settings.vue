<template>
  <div>
    <n-h2>设置</n-h2>

    <n-card title="连接状态" style="margin-bottom: 16px">
      <n-space align="center">
        <n-tag :type="connected ? 'success' : 'error'">
          {{ connected ? '已连接' : '未连接' }}
        </n-tag>
        <n-text depth="3">{{ bridgeUrl }}</n-text>
        <n-button size="small" @click="checkConnection">检测连接</n-button>
      </n-space>
    </n-card>

    <n-card title="关于">
      <n-descriptions :column="1" label-placement="left">
        <n-descriptions-item label="版本">0.1.0</n-descriptions-item>
        <n-descriptions-item label="技术栈">Electron + Vue 3 + FastAPI + Python</n-descriptions-item>
        <n-descriptions-item label="Python后端">contentforge (pip install -e .)</n-descriptions-item>
      </n-descriptions>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { NH2, NCard, NSpace, NTag, NText, NButton, NDescriptions, NDescriptionsItem } from 'naive-ui'
import api from '../composables/useBridge'

const bridgeUrl = window.contentForge?.bridgeUrl || 'http://127.0.0.1:21570'
const connected = ref(false)

async function checkConnection() {
  try {
    const res = await api.get('/api/health')
    connected.value = res.status === 200
  } catch {
    connected.value = false
  }
}

onMounted(() => checkConnection())
</script>
