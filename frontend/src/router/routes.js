const routes = [
  { path: "/login", component: () => import("../pages/LoginPage.vue") },
  {
    path: "/",
    component: () => import("../layouts/MainLayout.vue"),
    beforeEnter: () => (localStorage.getItem("access") ? true : "/login"),
    children: [
      { path: "", component: () => import("../pages/CalendarPage.vue") },
      {
        path: "inventory",
        component: () => import("../pages/InventoryPage.vue"),
      },
      {
        path: "knowledge",
        component: () => import("../pages/KnowledgePage.vue"),
      },
      {
        path: "knowledge/:id",
        component: () => import("../pages/ArticlePage.vue"),
      },
      { path: "garden", component: () => import("../pages/GardenPage.vue") },
      {
        path: "inventory/:id",
        component: () => import("../pages/PreparationPage.vue"),
      },
      {
        path: "garden/plants/:id",
        component: () => import("../pages/PlantPage.vue"),
      },
    ],
  },
  { path: "/:catchAll(.*)*", redirect: "/" },
];

export default routes;
