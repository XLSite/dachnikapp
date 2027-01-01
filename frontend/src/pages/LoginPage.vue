<template>
  <q-layout>
    <q-page-container>
      <q-page class="flex flex-center bg-green-1">
        <q-card style="width: 340px; max-width: 92vw" class="q-pa-md">
          <div class="text-h6 q-mb-md">🌱 Дачник</div>
          <q-form @submit="submit" class="q-gutter-md">
            <q-input
              v-model="username"
              label="Логин"
              autocomplete="username"
              outlined
            />
            <q-input
              v-model="password"
              type="password"
              label="Пароль"
              autocomplete="current-password"
              outlined
            />
            <q-btn
              type="submit"
              label="Войти"
              color="green-8"
              class="full-width"
              :loading="loading"
            />
          </q-form>
        </q-card>
      </q-page>
    </q-page-container>
  </q-layout>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useQuasar } from "quasar";
import { login } from "../api";

const $q = useQuasar();
const router = useRouter();
const username = ref("");
const password = ref("");
const loading = ref(false);

async function submit() {
  loading.value = true;
  try {
    await login(username.value, password.value);
    router.push("/");
  } catch (e) {
    $q.notify({ type: "negative", message: "Неверный логин или пароль" });
  } finally {
    loading.value = false;
  }
}
</script>
