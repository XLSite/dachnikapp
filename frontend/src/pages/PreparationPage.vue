<template>
  <q-page padding>
    <q-btn
      flat
      dense
      icon="arrow_back"
      label="К складу"
      to="/inventory"
      class="q-mb-sm"
    />

    <div v-if="!p" class="row justify-center q-pa-lg">
      <q-spinner color="green-8" size="2em" />
    </div>

    <template v-else>
      <div class="row items-center q-gutter-md no-wrap">
        <q-img
          v-if="p.image"
          :src="mediaUrl(p.image)"
          style="width: 96px; height: 96px; border-radius: 10px"
          fit="cover"
        />
        <div>
          <div class="text-h6">{{ p.name }}</div>
          <div class="text-caption text-grey">
            {{ p.kind
            }}<span v-if="p.manufacturer"> · {{ p.manufacturer }}</span>
          </div>
          <div class="q-mt-xs">
            <q-badge :color="p.is_low ? 'orange' : 'green'">
              {{ p.stock }} {{ p.unit }}
            </q-badge>
            <span class="text-caption text-grey q-ml-sm" v-if="p.min_stock">
              мин. {{ p.min_stock }}
            </span>
          </div>
        </div>
      </div>

      <q-list bordered separator class="q-mt-md">
        <q-item v-if="p.active_substance">
          <q-item-section>
            <q-item-label caption>Действующее вещество</q-item-label>
            {{ p.active_substance }}
          </q-item-section>
        </q-item>
        <q-item v-if="p.waiting_days">
          <q-item-section>
            <q-item-label caption>Срок ожидания до сбора урожая</q-item-label>
            {{ p.waiting_days }} дн.
          </q-item-section>
        </q-item>
        <q-item v-if="p.hazard_class">
          <q-item-section>
            <q-item-label caption>Класс опасности</q-item-label>
            {{ p.hazard_class }}
          </q-item-section>
        </q-item>
        <q-item v-if="p.unit_price">
          <q-item-section>
            <q-item-label caption
              >Цена за единицу (по последней покупке)</q-item-label
            >
            {{ p.unit_price }} ₽ / {{ p.unit }}
          </q-item-section>
        </q-item>
      </q-list>

      <div v-if="p.description" class="q-mt-md">
        <b>Описание</b>
        <div class="html-content" v-html="renderHtml(p.description)" />
      </div>
      <div v-if="p.usage" class="q-mt-md">
        <b>Применение и дозировка</b>
        <div class="html-content" v-html="renderHtml(p.usage)" />
      </div>

      <div v-if="p.crop_types.length" class="q-mt-md">
        <b>Культуры:</b>
        <q-chip
          v-for="x in p.crop_types"
          :key="x"
          dense
          size="sm"
          color="green-1"
          text-color="green-10"
          >{{ x }}</q-chip
        >
      </div>
      <div v-if="p.pests.length" class="q-mt-md">
        <b>Против вредителей:</b>
        <q-chip
          v-for="x in p.pests"
          :key="x"
          dense
          size="sm"
          color="orange-1"
          text-color="orange-9"
          >{{ x }}</q-chip
        >
      </div>
      <div v-if="p.diseases.length" class="q-mt-md">
        <b>Против болезней:</b>
        <q-chip
          v-for="x in p.diseases"
          :key="x"
          dense
          size="sm"
          color="red-1"
          text-color="red-9"
          >{{ x }}</q-chip
        >
      </div>

      <div v-if="p.movements.length" class="q-mt-lg">
        <b>Последние движения по складу</b>
        <q-markup-table flat dense class="q-mt-sm">
          <thead>
            <tr>
              <th class="text-left">Дата</th>
              <th class="text-left">Операция</th>
              <th class="text-left">Кол-во</th>
              <th class="text-left">Цена</th>
              <th class="text-left">Магазин</th>
              <th class="text-left">Годен до</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="m in p.movements" :key="m.date + m.type + m.quantity">
              <td>{{ ru(m.date) }}</td>
              <td>{{ m.type }}</td>
              <td>{{ m.quantity }}</td>
              <td>{{ m.price ?? "—" }}</td>
              <td>{{ m.shop || "—" }}</td>
              <td>{{ ru(m.expires_at) || "—" }}</td>
            </tr>
          </tbody>
        </q-markup-table>
      </div>

      <div v-if="articles.length" class="q-mt-lg">
        <b>Статьи базы знаний</b>
        <div v-for="a in articles" :key="a.id" class="q-mt-xs">
          <router-link :to="`/knowledge/${a.id}`">{{ a.title }}</router-link>
        </div>
      </div>
    </template>
  </q-page>
</template>

<script setup>
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
import { useQuasar } from "quasar";
import { api, errText } from "../api";
import { mediaUrl, ru } from "../utils";
import { renderHtml } from "../html";

const $q = useQuasar();
const route = useRoute();
const p = ref(null);
const articles = ref([]);

async function load(id) {
  p.value = null;
  articles.value = [];
  try {
    p.value = (await api.get(`/inventory/preparations/${id}`)).data;
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
    return;
  }
  try {
    articles.value = (
      await api.get(`/knowledge/linked/preparation/${id}`)
    ).data;
  } catch (e) {
    /* статьи не критичны */
  }
}

watch(
  () => route.params.id,
  (id) => id && load(id),
  { immediate: true },
);
</script>
