<template>
  <div class="page-container">
    <h2 class="page-title">学习统计</h2>
    
    <!-- 概览卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-value">{{ stats.total_words }}</div>
        <div class="stat-label">已学单词</div>
      </div>
      <div class="stat-card success">
        <div class="stat-value">{{ formatTime(stats.total_time) }}</div>
        <div class="stat-label">总学习时长</div>
      </div>
      <div class="stat-card warning">
        <div class="stat-value">{{ stats.accuracy_rate?.toFixed(1) }}%</div>
        <div class="stat-label">正确率</div>
      </div>
      <div class="stat-card danger">
        <div class="stat-value">{{ stats.streak_days }}</div>
        <div class="stat-label">连续学习天数</div>
      </div>
    </div>
    
    <!-- 今日数据 -->
    <div class="card">
      <h3 class="card-title">今日学习</h3>
      <el-row :gutter="20">
        <el-col :span="12">
          <div class="today-stat">
            <span class="label">学习单词</span>
            <span class="value">{{ stats.today_words }}</span>
          </div>
        </el-col>
        <el-col :span="12">
          <div class="today-stat">
            <span class="label">学习时长</span>
            <span class="value">{{ formatTime(stats.today_time) }}</span>
          </div>
        </el-col>
      </el-row>
    </div>
    
    <!-- 周学习趋势 -->
    <div class="card">
      <h3 class="card-title">本周学习趋势</h3>
      <v-chart :option="weeklyChartOption" style="height: 300px" autoresize />
    </div>
    
    <!-- 薄弱单词 -->
    <div class="card">
      <h3 class="card-title">薄弱单词</h3>
      <el-table :data="stats.weak_words" stripe>
        <el-table-column prop="word" label="单词" />
        <el-table-column prop="translation" label="翻译" />
        <el-table-column prop="mastery_level" label="掌握度">
          <template #default="{ row }">
            <el-progress :percentage="row.mastery_level" :color="getMasteryColor(row.mastery_level)" />
          </template>
        </el-table-column>
        <el-table-column prop="wrong_count" label="错误次数" width="100" />
      </el-table>
    </div>
    
    <!-- 分类统计 -->
    <div class="card">
      <h3 class="card-title">分类统计</h3>
      <v-chart :option="categoryChartOption" style="height: 300px" autoresize />
    </div>
    
    <!-- 等级进度 -->
    <div class="card">
      <h3 class="card-title">等级进度</h3>
      <div class="level-progress">
        <div class="level-info">
          <span class="current-level">Lv.{{ stats.level }}</span>
          <span class="exp-info">{{ stats.experience }} / {{ stats.level * 100 }} EXP</span>
        </div>
        <el-progress 
          :percentage="(stats.experience / (stats.level * 100)) * 100" 
          :stroke-width="20"
          :show-text="false"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart, PieChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import api from '../api'

use([CanvasRenderer, BarChart, PieChart, GridComponent, TooltipComponent, LegendComponent])

const stats = ref({
  total_words: 0,
  total_time: 0,
  accuracy_rate: 0,
  streak_days: 0,
  level: 1,
  experience: 0,
  today_words: 0,
  today_time: 0,
  weekly_data: [],
  monthly_data: [],
  weak_words: [],
  category_stats: []
})

const weeklyChartOption = computed(() => ({
  tooltip: { trigger: 'axis' },
  xAxis: {
    type: 'category',
    data: stats.value.weekly_data?.map(d => d.date.slice(5)) || []
  },
  yAxis: { type: 'value', name: '单词数' },
  series: [{
    name: '学习单词',
    type: 'bar',
    data: stats.value.weekly_data?.map(d => d.words) || [],
    itemStyle: { color: '#409eff' }
  }]
}))

const categoryChartOption = computed(() => ({
  tooltip: { trigger: 'item' },
  legend: { orient: 'vertical', left: 'left' },
  series: [{
    name: '分类',
    type: 'pie',
    radius: '50%',
    data: stats.value.category_stats?.map(c => ({
      name: getCategoryName(c.category),
      value: c.count
    })) || []
  }]
}))

onMounted(async () => {
  try {
    const res = await api.get('/api/stats/overview')
    stats.value = res.data
  } catch (e) {
    console.error(e)
  }
})

function formatTime(seconds) {
  if (!seconds) return '0分钟'
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  if (hours > 0) return `${hours}小时${minutes}分钟`
  return `${minutes}分钟`
}

function getMasteryColor(level) {
  if (level >= 80) return '#67c23a'
  if (level >= 50) return '#e6a23c'
  return '#f56c6c'
}

function getCategoryName(category) {
  const names = {
    daily: '日常',
    business: '商务',
    academic: '学术',
    travel: '旅游',
    technology: '科技',
    medical: '医学',
    legal: '法律',
    other: '其他'
  }
  return names[category] || category
}
</script>

<style scoped lang="scss">
.page-title {
  margin-bottom: 20px;
}

.today-stat {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  
  .label {
    color: #666;
  }
  
  .value {
    font-size: 24px;
    font-weight: bold;
    color: var(--primary-color);
  }
}

.level-progress {
  .level-info {
    display: flex;
    justify-content: space-between;
    margin-bottom: 12px;
    
    .current-level {
      font-size: 24px;
      font-weight: bold;
      color: var(--primary-color);
    }
    
    .exp-info {
      color: #666;
    }
  }
}
</style>
