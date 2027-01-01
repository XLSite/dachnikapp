<template>
  <q-layout view="hHh lpR fFf">
    <q-header class="bg-green-8">
      <q-toolbar>
        <q-toolbar-title>🌱 Дачник</q-toolbar-title>
        <q-btn flat round icon="logout" @click="logout" />
      </q-toolbar>
    </q-header>

    <q-page-container>
      <router-view />
    </q-page-container>

    <q-footer class="bg-white text-grey-8" elevated>
      <q-tabs active-color="green-8" indicator-color="green-8" no-caps>
        <q-route-tab to="/" exact icon="event" label="Календарь" />
        <q-route-tab to="/inventory" icon="inventory_2" label="Склад" />
        <q-route-tab to="/garden" icon="yard" label="Сад" />
        <q-route-tab to="/knowledge" icon="menu_book" label="Знания" />
      </q-tabs>
    </q-footer>
  </q-layout>
</template>

<script setup>
import { logout } from "../api";
</script>
