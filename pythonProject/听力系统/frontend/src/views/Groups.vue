<template>
  <div class="page-container">
    <div class="page-header">
      <h2>学习小组</h2>
      <el-button type="primary" @click="showCreateDialog = true" v-if="authStore.isLoggedIn">
        <el-icon><Plus /></el-icon> 创建小组
      </el-button>
    </div>
    
    <!-- 我的小组 -->
    <div class="card" v-if="authStore.isLoggedIn && myGroups.length > 0">
      <h3 class="card-title">我的小组</h3>
      <div class="groups-grid">
        <div 
          v-for="group in myGroups" 
          :key="group.id" 
          class="group-card"
          @click="$router.push(`/groups/${group.id}`)"
        >
          <div class="group-avatar">{{ group.name[0] }}</div>
          <div class="group-info">
            <div class="group-name">{{ group.name }}</div>
            <div class="group-desc">{{ group.description || '暂无描述' }}</div>
          </div>
          <div class="group-stats">
            <el-tag size="small">{{ group.role === 'owner' ? '群主' : '成员' }}</el-tag>
            <span>{{ group.member_count }} 人</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 搜索 -->
    <div class="card">
      <div class="search-bar">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索小组" 
          prefix-icon="Search"
          @keyup.enter="searchGroups"
          clearable
        />
        <el-button type="primary" @click="searchGroups">搜索</el-button>
      </div>
    </div>
    
    <!-- 公开小组 -->
    <div class="card">
      <h3 class="card-title">公开小组</h3>
      <div class="groups-grid">
        <div 
          v-for="group in publicGroups" 
          :key="group.id" 
          class="group-card"
          @click="$router.push(`/groups/${group.id}`)"
        >
          <div class="group-avatar">{{ group.name[0] }}</div>
          <div class="group-info">
            <div class="group-name">{{ group.name }}</div>
            <div class="group-desc">{{ group.description || '暂无描述' }}</div>
          </div>
          <div class="group-stats">
            <span>{{ group.member_count }} 人</span>
          </div>
        </div>
      </div>
      <el-empty v-if="publicGroups.length === 0" description="暂无公开小组" />
    </div>
    
    <!-- 创建小组对话框 -->
    <el-dialog v-model="showCreateDialog" title="创建学习小组" width="500px">
      <el-form :model="newGroup" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="newGroup.name" placeholder="小组名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newGroup.description" type="textarea" rows="3" placeholder="小组描述" />
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="newGroup.is_public" />
          <span class="tip">公开小组可被所有人搜索和加入</span>
        </el-form-item>
        <el-form-item label="人数上限">
          <el-input-number v-model="newGroup.max_members" :min="10" :max="500" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createGroup" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useAuthStore } from '../stores/auth'
import api from '../api'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const myGroups = ref([])
const publicGroups = ref([])
const searchKeyword = ref('')
const showCreateDialog = ref(false)
const creating = ref(false)

const newGroup = reactive({
  name: '',
  description: '',
  is_public: true,
  max_members: 100
})

onMounted(() => {
  fetchGroups()
  if (authStore.isLoggedIn) {
    fetchMyGroups()
  }
})

async function fetchGroups() {
  try {
    const res = await api.get('/api/groups')
    publicGroups.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function fetchMyGroups() {
  try {
    const res = await api.get('/api/groups/my/groups')
    myGroups.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function searchGroups() {
  try {
    const res = await api.get('/api/groups', {
      params: { search: searchKeyword.value }
    })
    publicGroups.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function createGroup() {
  if (!newGroup.name) {
    ElMessage.warning('请输入小组名称')
    return
  }
  
  creating.value = true
  try {
    await api.post('/api/groups', newGroup)
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    fetchGroups()
    fetchMyGroups()
    
    Object.assign(newGroup, {
      name: '',
      description: '',
      is_public: true,
      max_members: 100
    })
  } finally {
    creating.value = false
  }
}
</script>

<style scoped lang="scss">
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-bar {
  display: flex;
  gap: 12px;
  
  .el-input {
    flex: 1;
  }
}

.groups-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.tip {
  margin-left: 12px;
  font-size: 12px;
  color: #999;
}
</style>
