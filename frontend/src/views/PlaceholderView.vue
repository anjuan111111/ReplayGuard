<template>
  <div class="card placeholder">
    <el-empty :description="`${title} · 将在 ${milestone} 迭代实现`">
      <p class="placeholder-desc">{{ desc }}</p>
      <el-button type="primary" @click="router.push('/')">返回工作台</el-button>
    </el-empty>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const title = computed(() => (route.meta.title as string) || '功能')
const milestone = computed(() => (route.meta.milestone as string) || '后续')
const desc = computed(() => (route.meta.desc as string) || '')
</script>
