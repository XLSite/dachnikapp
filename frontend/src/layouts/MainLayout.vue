<template>
  <q-layout view="hHh LpR fFf">
    <q-header class="app-header" elevated>
      <q-toolbar>
        <q-toolbar-title class="text-weight-medium">
          <span class="app-logo">🌱</span> Дачник
        </q-toolbar-title>

        <q-btn
          flat
          dense
          round
          icon="admin_panel_settings"
          tag="a"
          href="/admin/"
          target="_blank"
        >
          <q-tooltip>Админка</q-tooltip>
        </q-btn>
        <q-btn flat dense round icon="logout" @click="onLogout">
          <q-tooltip>Выйти</q-tooltip>
        </q-btn>
      </q-toolbar>
    </q-header>

    <q-drawer
      v-model="drawer"
      show-if-above
      :width="230"
      bordered
      class="app-drawer"
    >
      <q-list padding>
        <q-item-label header class="text-grey-6">Разделы</q-item-label>
        <q-item
          v-for="m in menu"
          :key="m.to"
          clickable
          :to="m.to"
          exact
          active-class="app-menu-active"
          class="rounded-borders"
        >
          <q-item-section avatar><q-icon :name="m.icon" /></q-item-section>
          <q-item-section>{{ m.label }}</q-item-section>
        </q-item>

        <q-separator spaced />

        <q-item
          clickable
          tag="a"
          href="/admin/"
          target="_blank"
          class="rounded-borders"
        >
          <q-item-section avatar
            ><q-icon name="admin_panel_settings"
          /></q-item-section>
          <q-item-section>Админка</q-item-section>
        </q-item>
      </q-list>
    </q-drawer>

    <q-page-container>
      <router-view />
    </q-page-container>

    <q-footer v-if="$q.screen.lt.md" class="bg-white" elevated>
      <q-tabs
        active-color="primary"
        indicator-color="primary"
        no-caps
        class="text-grey-7"
      >
        <q-route-tab
          v-for="m in menu"
          :key="m.to"
          :to="m.to"
          exact
          :icon="m.icon"
          :label="m.label"
        />
      </q-tabs>
    </q-footer>
  </q-layout>
</template>

<script setup>
import { ref } from "vue";
import { logout } from "../api";

const drawer = ref(false);

const menu = [
  { to: "/", icon: "event", label: "Календарь" },
  { to: "/garden", icon: "yard", label: "Сад" },
  { to: "/inventory", icon: "inventory_2", label: "Склад" },
  { to: "/knowledge", icon: "menu_book", label: "Знания" },
];

function onLogout() {
  logout();
}
</script>
