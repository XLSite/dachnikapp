<template>
  <q-page padding>
    <div class="text-h6 q-mb-sm">Сад</div>

    <q-tabs
      v-model="tab"
      dense
      active-color="green-8"
      indicator-color="green-8"
      no-caps
      align="left"
      class="q-mb-sm"
    >
      <q-tab name="plants" label="Растения" />
      <q-tab name="plots" label="Участки" />
      <q-tab name="crops" label="Культуры" />
      <q-tab name="pests" label="Вредители" />
      <q-tab name="diseases" label="Болезни" />
    </q-tabs>

    <q-input
      v-model="filter"
      dense
      outlined
      clearable
      placeholder="Поиск"
      class="q-mb-sm"
    >
      <template #prepend><q-icon name="search" /></template>
    </q-input>

    <div v-if="loading" class="row justify-center q-pa-lg">
      <q-spinner color="green-8" size="2em" />
    </div>

    <!-- Растения: таблица с сортировкой -->
    <q-markup-table v-else-if="tab === 'plants'" flat bordered dense wrap-cells>
      <thead>
        <tr>
          <th class="text-left cursor-pointer" @click="sortBy('plot')">
            Участок <q-icon :name="sortIcon('plot')" size="16px" />
          </th>
          <th class="text-left cursor-pointer" @click="sortBy('crop')">
            Вид культуры <q-icon :name="sortIcon('crop')" size="16px" />
          </th>
          <th class="text-left cursor-pointer" @click="sortBy('variety')">
            Сорт <q-icon :name="sortIcon('variety')" size="16px" />
          </th>
          <th class="text-left cursor-pointer" @click="sortBy('planted_at')">
            Дата посадки <q-icon :name="sortIcon('planted_at')" size="16px" />
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="p in filtered"
          :key="p.id"
          class="cursor-pointer"
          @click="openPlant(p.id)"
        >
          <td>{{ p.plot || "—" }}</td>
          <td>{{ p.crop }}</td>
          <td>{{ p.variety || "—" }}</td>
          <td>{{ ru(p.planted_at) || "—" }}</td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="4" class="text-center text-grey">Пока пусто</td>
        </tr>
      </tbody>
    </q-markup-table>

    <!-- Участки -->
    <q-list v-else-if="tab === 'plots'" bordered separator>
      <q-item v-for="p in filtered" :key="p.id">
        <q-item-section>
          <q-item-label>{{ p.name }}</q-item-label>
          <q-item-label caption v-if="p.description">{{
            p.description
          }}</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-badge color="green-2" text-color="green-10"
            >{{ p.plants_count }} раст.</q-badge
          >
        </q-item-section>
      </q-item>
      <q-item v-if="!filtered.length"
        ><q-item-section>Пока пусто</q-item-section></q-item
      >
    </q-list>

    <!-- Культуры -->
    <q-list v-else-if="tab === 'crops'" bordered separator>
      <q-item v-for="c in filtered" :key="c.id">
        <q-item-section avatar v-if="c.image">
          <q-img
            :src="mediaUrl(c.image)"
            style="width: 48px; height: 48px; border-radius: 8px"
            fit="cover"
          />
        </q-item-section>
        <q-item-section>
          <q-item-label>{{ c.name }}</q-item-label>
          <q-item-label caption
            >{{ c.category }} · растений: {{ c.plants_count }}</q-item-label
          >
          <q-item-label caption v-if="c.description">{{
            c.description
          }}</q-item-label>
          <div class="q-mt-xs" v-if="c.pests.length || c.diseases.length">
            <q-chip
              v-for="x in c.pests"
              :key="'p' + x"
              dense
              size="sm"
              color="orange-1"
              text-color="orange-9"
              >🐛 {{ x }}</q-chip
            >
            <q-chip
              v-for="x in c.diseases"
              :key="'d' + x"
              dense
              size="sm"
              color="red-1"
              text-color="red-9"
              >🦠 {{ x }}</q-chip
            >
          </div>
        </q-item-section>
      </q-item>
      <q-item v-if="!filtered.length"
        ><q-item-section>Пока пусто</q-item-section></q-item
      >
    </q-list>

    <!-- Вредители и болезни -->
    <q-list v-else bordered separator>
      <q-expansion-item
        v-for="x in filtered"
        :key="x.id"
        :label="x.name"
        :caption="x.latin_name || x.kind || ''"
        expand-separator
      >
        <q-card flat>
          <q-card-section class="q-pt-none">
            <q-img
              v-if="x.image"
              :src="mediaUrl(x.image)"
              style="max-height: 180px; border-radius: 8px"
              fit="contain"
              class="q-mb-sm"
            />
            <div
              v-if="x.description"
              class="html-content"
              v-html="renderHtml(x.description)"
            />
            <div v-if="x.symptoms" class="q-mt-sm">
              <b>Признаки:</b>
              <div class="html-content" v-html="renderHtml(x.symptoms)" />
            </div>
            <div v-if="x.control_methods" class="q-mt-sm">
              <b>Меры борьбы:</b>
              <div
                class="html-content"
                v-html="renderHtml(x.control_methods)"
              />
            </div>

            <div v-if="x.crop_types.length" class="q-mt-sm">
              <q-chip
                v-for="c in x.crop_types"
                :key="c"
                dense
                size="sm"
                color="green-1"
                text-color="green-10"
                >{{ c }}</q-chip
              >
            </div>
          </q-card-section>
        </q-card>
      </q-expansion-item>
      <q-item v-if="!filtered.length"
        ><q-item-section>Пока пусто</q-item-section></q-item
      >
    </q-list>
  </q-page>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { useQuasar } from "quasar";
import { api, errText } from "../api";
import { mediaUrl, ru } from "../utils";
import { renderHtml } from "../html";

const $q = useQuasar();
const router = useRouter();
const tab = ref("plants");
const filter = ref("");
const loading = ref(false);
const data = ref({
  plants: null,
  plots: null,
  crops: null,
  pests: null,
  diseases: null,
});

// Сортировка таблицы растений
const sortKey = ref("crop");
const sortDir = ref("asc");

function sortBy(key) {
  if (sortKey.value === key) {
    sortDir.value = sortDir.value === "asc" ? "desc" : "asc";
  } else {
    sortKey.value = key;
    sortDir.value = "asc";
  }
}

function sortIcon(key) {
  if (sortKey.value !== key) return "unfold_more";
  return sortDir.value === "asc" ? "arrow_upward" : "arrow_downward";
}

const filtered = computed(() => {
  let items = data.value[tab.value] || [];
  const q = filter.value.trim().toLowerCase();
  if (q)
    items = items.filter((x) => JSON.stringify(x).toLowerCase().includes(q));

  if (tab.value === "plants") {
    const k = sortKey.value;
    const dir = sortDir.value === "asc" ? 1 : -1;
    items = [...items].sort((a, b) => {
      const va = (a[k] ?? "").toString().toLowerCase();
      const vb = (b[k] ?? "").toString().toLowerCase();
      return va.localeCompare(vb, "ru") * dir;
    });
  }
  return items;
});

function openPlant(id) {
  router.push(`/garden/plants/${id}`);
}

async function load(name) {
  if (data.value[name]) return;
  loading.value = true;
  try {
    data.value[name] = (await api.get(`/garden/${name}`)).data;
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
  } finally {
    loading.value = false;
  }
}

watch(tab, (name) => load(name), { immediate: true });
</script>
