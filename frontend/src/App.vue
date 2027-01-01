<template>
  <router-view />
</template>

<script setup>
import { onBeforeUnmount, onMounted } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();
const toLogin = () => router.push("/login");

onMounted(() => window.addEventListener("auth-lost", toLogin));
onBeforeUnmount(() => window.removeEventListener("auth-lost", toLogin));
</script>
