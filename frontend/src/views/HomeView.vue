<template>
  <div class="home">
    <section class="hero">
      <div>
        <div class="hero-badge">M1 · 环境与骨架</div>
        <h1>接口流量录制回放平台</h1>
        <p>录制 → 用例 → 回放 → 差异 → 报告，把 litemall 的真实操作流量沉淀为可管理的接口回归资产。</p>
      </div>
      <div class="hero-status">
        <div class="status-item">
          <span>后端服务</span>
          <el-tag :type="apiTag.type" effect="dark" round>{{ apiTag.text }}</el-tag>
        </div>
        <div class="status-item">
          <span>平台 MySQL</span>
          <el-tag :type="dbTag.type" effect="dark" round>{{ dbTag.text }}</el-tag>
        </div>
        <el-button :loading="loading" size="small" @click="loadHealth">重新检测</el-button>
      </div>
    </section>

    <section class="card">
      <h2>主链路进度</h2>
      <el-steps :active="0" align-center finish-status="success" process-status="process">
        <el-step title="录制会话" description="M3 · mitmdump 抓包与脱敏" />
        <el-step title="用例生成" description="M4 · 流量转 YAML 用例" />
        <el-step title="回放执行" description="M5 · Worker 顺序执行" />
        <el-step title="差异对比" description="M6 · JSON Diff 与忽略规则" />
        <el-step title="运行报告" description="M6 · 字段级差异定位" />
      </el-steps>
    </section>

    <section class="grid">
      <div class="card">
        <h2>当前里程碑：M1 环境与骨架</h2>
        <ul class="check-list">
          <li><el-icon color="#16a34a"><CircleCheck /></el-icon>独立仓库 ReplayGuard（与 api-tests 完全分离）</li>
          <li><el-icon color="#16a34a"><CircleCheck /></el-icon>后端 venv + FastAPI 骨架，<code>/docs</code> 可访问</li>
          <li><el-icon color="#16a34a"><CircleCheck /></el-icon>前端 Vue3 + Element Plus 骨架</li>
          <li><el-icon color="#16a34a"><CircleCheck /></el-icon>独立 litemall 环境（VM 备份方案，独立端口/库/账号）</li>
          <li><el-icon color="#16a34a"><CircleCheck /></el-icon>平台 MySQL：replayguard 库与 replayguard 账号</li>
        </ul>
      </div>
      <div class="card">
        <h2>独立环境地址</h2>
        <el-table :data="envRows" size="small" :show-header="false">
          <el-table-column prop="name" label="组件" width="130" />
          <el-table-column prop="addr" label="地址" />
        </el-table>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

type CheckState = 'checking' | 'ok' | 'error'

const loading = ref(false)
const apiState = ref<CheckState>('checking')
const dbState = ref<CheckState>('checking')

const envRows = [
  { name: '平台后端', addr: 'http://127.0.0.1:8000/docs' },
  { name: '平台前端', addr: 'http://127.0.0.1:5173' },
  { name: '平台 MySQL', addr: '127.0.0.1:13306 / replayguard' },
  { name: 'litemall API', addr: 'http://127.0.0.1:18080' },
  { name: 'litemall 后台', addr: 'http://127.0.0.1:19527' },
  { name: 'litemall H5', addr: 'http://127.0.0.1:16255' },
]

function toTag(state: CheckState) {
  if (state === 'ok') return { type: 'success' as const, text: '可用' }
  if (state === 'error') return { type: 'danger' as const, text: '不可用' }
  return { type: 'warning' as const, text: '检测中' }
}
const apiTag = computed(() => toTag(apiState.value))
const dbTag = computed(() => toTag(dbState.value))

async function loadHealth() {
  loading.value = true
  apiState.value = 'checking'
  dbState.value = 'checking'
  try {
    const resp = await fetch('/api/health')
    apiState.value = resp.ok ? 'ok' : 'error'
  } catch {
    apiState.value = 'error'
  }
  try {
    const resp = await fetch('/api/health/db')
    dbState.value = resp.ok ? 'ok' : 'error'
  } catch {
    dbState.value = 'error'
  }
  loading.value = false
}

onMounted(loadHealth)
</script>
