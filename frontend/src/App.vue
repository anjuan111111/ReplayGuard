<template>
  <el-container class="app-shell">
    <el-aside width="220px" class="app-aside">
      <div class="brand">
        <div class="brand-mark">RG</div>
        <div>
          <div class="brand-name">ReplayGuard</div>
          <div class="brand-sub">接口流量录制回放平台</div>
        </div>
      </div>
      <el-menu :default-active="route.path" router class="side-menu">
        <el-menu-item index="/">
          <el-icon><DataBoard /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/projects">
          <el-icon><FolderOpened /></el-icon>
          <span>项目与环境</span>
        </el-menu-item>
        <el-menu-item index="/recordings">
          <el-icon><VideoCamera /></el-icon>
          <span>录制会话</span>
        </el-menu-item>
        <el-menu-item index="/cases">
          <el-icon><Document /></el-icon>
          <span>用例管理</span>
        </el-menu-item>
        <el-menu-item index="/runs">
          <el-icon><Monitor /></el-icon>
          <span>运行记录</span>
        </el-menu-item>
      </el-menu>
      <div class="aside-footer">v0.1.0 · M1 骨架</div>
    </el-aside>
    <el-container>
      <el-header class="app-header">
        <div class="header-title">{{ (route.meta.title as string) || '工作台' }}</div>
        <el-tag type="info" effect="plain" round>单用户 · 本地运行</el-tag>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
</script>
