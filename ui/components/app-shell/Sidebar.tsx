import {
  LayoutGrid,
  Building2,
  Users,
  BarChart2,
  Shield,
  Settings,
  LogOut,
} from "lucide-react";
import type { AdvisorMe } from "@/lib/types";
import { initials } from "@/lib/format";
import { signOutAction } from "@/app/login/actions";

interface NavItem {
  label: string;
  icon: React.ReactNode;
  active?: boolean;
  badge?: number | null;
  href?: string;
}

function NavLink({ item }: { item: NavItem }) {
  const iconColor = item.active ? "var(--amber-400)" : "var(--sidebar-text-muted)";
  const textColor = item.active ? "var(--text-on-dark)" : "var(--sidebar-text)";

  const inner = (
    <div
      className="flex items-center gap-2.5 px-3 py-2 rounded-lg relative"
      style={{
        background: item.active ? "var(--sidebar-active-bg)" : "transparent",
        color: textColor,
        fontSize: "var(--text-sm)",
        fontWeight: item.active ? "var(--weight-semibold)" : "var(--weight-medium)",
        borderLeft: item.active
          ? "2px solid var(--sidebar-active-bar)"
          : "2px solid transparent",
        marginLeft: -2,
        transition: "background 0.12s",
        userSelect: "none",
      }}
    >
      <span style={{ color: iconColor, display: "flex", flexShrink: 0 }}>
        {item.icon}
      </span>
      <span style={{ flex: 1, minWidth: 0 }}>{item.label}</span>
      {item.badge != null && (
        <span
          style={{
            fontSize: "var(--text-2xs)",
            fontWeight: "var(--weight-bold)",
            background: "rgba(255,255,255,0.12)",
            color: "var(--sidebar-text)",
            borderRadius: "var(--radius-full)",
            padding: "1px 7px",
          }}
        >
          {item.badge}
        </span>
      )}
    </div>
  );

  if (item.href) {
    return (
      <a href={item.href} style={{ textDecoration: "none" }}>
        {inner}
      </a>
    );
  }

  // Non-clickable placeholder items
  return (
    <div style={{ cursor: "default", opacity: item.active ? 1 : 0.6 }}>{inner}</div>
  );
}

interface Props {
  advisor: AdvisorMe;
  householdCount: number;
}

export default function Sidebar({ advisor, householdCount }: Props) {
  const navItems: NavItem[] = [
    {
      label: "Dashboard",
      icon: <LayoutGrid size={16} strokeWidth={2} />,
    },
    {
      label: "Firm Structure",
      icon: <Building2 size={16} strokeWidth={2} />,
      active: true,
      href: "/dashboard",
    },
    {
      label: "Households",
      icon: <Users size={16} strokeWidth={2} />,
      badge: householdCount,
    },
    {
      label: "Reports",
      icon: <BarChart2 size={16} strokeWidth={2} />,
    },
    {
      label: "Compliance",
      icon: <Shield size={16} strokeWidth={2} />,
    },
  ];

  const userInitials = initials(advisor.first_name, advisor.last_name);

  return (
    <aside
      style={{
        width: "var(--sidebar-width)",
        minHeight: "100vh",
        position: "fixed",
        top: 0,
        left: 0,
        bottom: 0,
        background: "linear-gradient(180deg, var(--sidebar-bg-from) 0%, var(--sidebar-bg-to) 100%)",
        display: "flex",
        flexDirection: "column",
        zIndex: 30,
        borderRight: "1px solid rgba(255,255,255,0.05)",
      }}
    >
      {/* Logo / wordmark */}
      <div
        className="flex items-center gap-2.5 px-4 py-5"
        style={{ borderBottom: "1px solid rgba(255,255,255,0.06)" }}
      >
        {/* Amber "U" tile */}
        <div
          className="flex items-center justify-center rounded-lg shrink-0"
          style={{
            width: 32,
            height: 32,
            background: "var(--amber-500)",
            fontSize: "var(--text-md)",
            fontWeight: "var(--weight-heavy)",
            color: "var(--navy-900)",
          }}
        >
          U
        </div>
        <div className="flex flex-col leading-none">
          <span
            style={{
              fontSize: "var(--text-md)",
              fontWeight: "var(--weight-bold)",
              color: "var(--text-on-dark)",
              letterSpacing: "var(--tracking-tight)",
            }}
          >
            Unified
          </span>
          <span
            style={{
              fontSize: "var(--text-2xs)",
              fontWeight: "var(--weight-semibold)",
              color: "var(--sidebar-text-muted)",
              textTransform: "uppercase",
              letterSpacing: "0.1em",
              marginTop: 1,
            }}
          >
            Advisory Platform
          </span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex flex-col gap-0.5 px-3 pt-4 flex-1">
        {navItems.map((item) => (
          <NavLink key={item.label} item={item} />
        ))}
      </nav>

      {/* Settings — pinned above footer */}
      <div className="px-3 pb-2">
        <NavLink
          item={{
            label: "Settings",
            icon: <Settings size={16} strokeWidth={2} />,
          }}
        />
      </div>

      {/* Footer — user info + sign-out */}
      <div
        className="px-3 py-3 flex items-center gap-2.5"
        style={{ borderTop: "1px solid rgba(255,255,255,0.06)" }}
      >
        {/* Initials avatar */}
        <div
          className="flex items-center justify-center rounded-full shrink-0"
          style={{
            width: 32,
            height: 32,
            background: "var(--amber-500)",
            color: "var(--navy-900)",
            fontSize: "var(--text-xs)",
            fontWeight: "var(--weight-bold)",
          }}
        >
          {userInitials}
        </div>

        {/* Name + title */}
        <div className="flex flex-col leading-none min-w-0 flex-1">
          <span
            style={{
              fontSize: "var(--text-sm)",
              fontWeight: "var(--weight-semibold)",
              color: "var(--text-on-dark)",
              overflow: "hidden",
              textOverflow: "ellipsis",
              whiteSpace: "nowrap",
            }}
          >
            {advisor.first_name} {advisor.last_name}
          </span>
          {advisor.title && (
            <span
              style={{
                fontSize: "var(--text-2xs)",
                color: "var(--sidebar-text-muted)",
                overflow: "hidden",
                textOverflow: "ellipsis",
                whiteSpace: "nowrap",
                marginTop: 2,
              }}
            >
              {advisor.title}
            </span>
          )}
        </div>

        {/* Sign out */}
        <form action={signOutAction}>
          <button
            type="submit"
            title="Sign out"
            style={{
              background: "none",
              border: "none",
              cursor: "pointer",
              color: "var(--sidebar-text-muted)",
              display: "flex",
              alignItems: "center",
              padding: 4,
              borderRadius: "var(--radius-sm)",
            }}
          >
            <LogOut size={15} strokeWidth={2} />
          </button>
        </form>
      </div>
    </aside>
  );
}
