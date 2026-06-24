<template>
  <n-config-provider :theme="darkTheme">
    <n-message-provider>
      <n-layout has-sider style="height: 100vh">
        <n-layout-sider
          bordered
          :width="220"
          :collapsed-width="64"
          collapse-mode="width"
          :collapsed="collapsed"
          show-trigger
          @collapse="collapsed = true"
          @expand="collapsed = false"
        >
          <div style="padding: 16px; text-align: center; font-size: 18px; font-weight: 700; color: #63e2b7">
            <span v-if="!collapsed">ContentForge</span>
            <span v-else>CF</span>
          </div>
          <n-menu
            :options="menuOptions"
            :collapsed="collapsed"
            :collapsed-width="64"
            :value="activeKey"
            @update:value="handleMenuClick"
          />
        </n-layout-sider>
        <n-layout style="flex: 1; overflow: auto;">
          <n-layout-content content-style="padding: 24px; min-height: 100%;">
            <router-view />
          </n-layout-content>
        </n-layout>
      </n-layout>
    </n-message-provider>
  </n-config-provider>
</template>

<script setup lang="ts">
import { ref, computed, h } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { darkTheme, NConfigProvider, NLayout, NLayoutSider, NLayoutContent, NMenu, NMessageProvider, NIcon } from 'naive-ui'
import {
  HomeOutline,
  DocumentTextOutline,
  CreateOutline,
  SettingsOutline,
} from '@vicons/ionicons5'

const router = useRouter()
const route = useRoute()
const collapsed = ref(false)

const activeKey = computed(() => route.name as string)

function renderIcon(icon: any) {
  return () => h(NIcon, null, { default: () => h(icon) })
}

const menuOptions = [
  { label: '仪表盘', key: 'dashboard', icon: renderIcon(HomeOutline) },
  { label: '素材库', key: 'sources', icon: renderIcon(DocumentTextOutline) },
  { label: '内容生成', key: 'generate-v3', icon: renderIcon(CreateOutline) },
  { label: '设置', key: 'settings', icon: renderIcon(SettingsOutline) },
]

function handleMenuClick(key: string) {
  router.push({ name: key })
}
</script>

<style>
html, body {
  margin: 0;
  padding: 0;
  height: 100%;
  background: #101014;
}
#app {
  height: 100%;
}
</style>
