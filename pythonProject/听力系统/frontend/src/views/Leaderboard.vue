<template>
  <div class="page-container">
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">排行榜</h2>
        <el-radio-group v-model="period" @change="fetchLeaderboard">
          <el-radio-button label="all">总榜</el-radio-button>
          <el-radio-button label="week">周榜</el-radio-button>
          <el-radio-button label="month">月榜</el-radio-button>
        </el-radio-group>
      </div>
      
      <!-- 前三名 -->
      <div class="top-three" v-if="leaderboard.length >= 3">
        <div class="top-item second">
          <div class="rank-badge">2</div>
          <el-avatar :size="60">{{ leaderboard[1]?.username?.[0] }}</el-avatar>
          <div class="username">{{ leaderboard[1]?.username }}</div>
          <div class="words">{{ leaderboard[1]?.total_words }} 词</div>
        </div>
        <div class="top-item first">
          <div class="crown">👑</div>
          <div class="rank-badge">1</div>
          <el-avatar :size="80">{{ leaderboard[0]?.username?.[0] }}</el-avatar>
          <div class="username">{{ leaderboard[0]?.username }}</div>
          <div class="words">{{ leaderboard[0]?.total_words }} 词</div>
        </div>
        <div class="top-item third">
          <div class="rank-badge">3</div>
          <el-avatar :size="60">{{ leaderboard[2]?.username?.[0] }}</el-avatar>
          <div class="username">{{ leaderboard[2]?.username }}</div>
          <div class="words">{{ leaderboard[2]?.total_words }} 词</div>
        </div>
      </div>
      
      <!-- 排行列表 -->
      <div class="leaderboard-list">
        <div 
          v-for="(item, index) in leaderboard.slice(3)" 
          :key="item.user_id"
          class="leaderboard-item"
        >
          <div :class="['rank', `rank-${index + 4}`]">{{ index + 4 }}</div>
          <div class="user-info">
            <el-avatar :size="40">{{ item.username?.[0] }}</el-avatar>
            <span class="username">{{ item.username }}</span>
          </div>
          <div class="stats">
            <div class="stat-item">
              <span class="value">{{ item.total_words }}</span>
              <span class="label">单词</span>
            </div>
            <div class="stat-item">
              <span class="value">{{ item.accuracy_rate?.toFixed(1) }}%</span>
              <span class="label">正确率</span>
            </div>
            <div class="stat-item">
              <span class="value">{{ item.streak_days }}</span>
              <span class="label">连续天数</span>
            </div>
          </div>
        </div>
      </div>
      
      <el-empty v-if="leaderboard.length === 0" description="暂无数据" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const period = ref('all')
const leaderboard = ref([])

onMounted(() => {
  fetchLeaderboard()
})

async function fetchLeaderboard() {
  try {
    const res = await api.get('/api/stats/leaderboard', {
      params: { period: period.value }
    })
    leaderboard.value = res.data
  } catch (e) {
    console.error(e)
  }
}
</script>

<style scoped lang="scss">
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.top-three {
  display: flex;
  justify-content: center;
  align-items: flex-end;
  gap: 40px;
  margin-bottom: 40px;
  padding: 20px;
  
  .top-item {
    text-align: center;
    position: relative;
    
    .crown {
      font-size: 32px;
      position: absolute;
      top: -40px;
      left: 50%;
      transform: translateX(-50%);
    }
    
    .rank-badge {
      position: absolute;
      bottom: 80px;
      left: 50%;
      transform: translateX(-50%);
      width: 24px;
      height: 24px;
      border-radius: 50%;
      background: #409eff;
      color: #fff;
      font-weight: bold;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 12px;
    }
    
    &.first {
      .rank-badge {
        background: #ffd700;
        width: 28px;
        height: 28px;
        bottom: 100px;
      }
    }
    
    &.second .rank-badge {
      background: #c0c0c0;
    }
    
    &.third .rank-badge {
      background: #cd7f32;
    }
    
    .username {
      margin-top: 12px;
      font-weight: 600;
    }
    
    .words {
      color: #666;
      font-size: 14px;
      margin-top: 4px;
    }
  }
}

.leaderboard-list {
  .leaderboard-item {
    display: flex;
    align-items: center;
    padding: 16px;
    border-bottom: 1px solid #eee;
    
    &:last-child {
      border-bottom: none;
    }
    
    &:hover {
      background: #f5f7fa;
    }
    
    .rank {
      width: 40px;
      font-size: 18px;
      font-weight: bold;
      color: #999;
    }
    
    .user-info {
      flex: 1;
      display: flex;
      align-items: center;
      gap: 12px;
      
      .username {
        font-weight: 500;
      }
    }
    
    .stats {
      display: flex;
      gap: 30px;
      
      .stat-item {
        text-align: center;
        
        .value {
          display: block;
          font-size: 16px;
          font-weight: 600;
          color: var(--primary-color);
        }
        
        .label {
          font-size: 12px;
          color: #999;
        }
      }
    }
  }
}
</style>
