import React from "react";
import type { PluginRouteConfig, PluginNavItem } from "@/types/plugin-routes";

export const pluginMetadata = {
  name:         "crm",
  displayName:  "CRM",
  version:      "1.0.0",
  licenseTier:  "agpl",
  description:  "Contacts, activities, pipeline, and leads.",
};

const ContactsPage  = React.lazy(() => import("./pages/ContactsPage"));
const ActivitiesPage = React.lazy(() => import("./pages/ActivitiesPage"));
const PipelinePage  = React.lazy(() => import("./pages/PipelinePage"));
const LeadsPage     = React.lazy(() => import("./pages/LeadsPage"));

export const pluginRoutes: PluginRouteConfig[] = [
  { path: "/crm/contacts",   component: ContactsPage,   pluginId: "crm", pluginName: "CRM", label: "Contacts"   },
  { path: "/crm/activities", component: ActivitiesPage, pluginId: "crm", pluginName: "CRM", label: "Activities" },
  { path: "/crm/pipeline",   component: PipelinePage,   pluginId: "crm", pluginName: "CRM", label: "Pipeline"   },
  { path: "/crm/leads",      component: LeadsPage,      pluginId: "crm", pluginName: "CRM", label: "Leads"      },
];

export const navItems: PluginNavItem[] = [
  { id: "crm-contacts",   path: "/crm/contacts",   label: "Contacts",   icon: "Users",         priority: 30 },
  { id: "crm-activities", path: "/crm/activities", label: "Activities", icon: "CalendarCheck",  priority: 31 },
  { id: "crm-pipeline",   path: "/crm/pipeline",   label: "Pipeline",   icon: "FolderKanban",   priority: 32 },
  { id: "crm-leads",      path: "/crm/leads",      label: "Leads",      icon: "UserPlus",       priority: 33 },
];
