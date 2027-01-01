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
    ],
  },
  { path: "/:catchAll(.*)*", redirect: "/" },
];

export default routes;
