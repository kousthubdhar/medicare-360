import { useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { NAVIGATION, ROLE_BASE } from "../config/navigation";

export default function ComingSoon() {
  const { user } = useAuth();
  const { pathname } = useLocation();
  const item = user && NAVIGATION[user.role].find((i) => `${ROLE_BASE[user.role]}/${i.to}` === pathname);
  return (
    <div className="mx-auto max-w-xl py-16 text-center">
      <h1 className="text-xl font-semibold">{item?.label ?? "Page not found"}</h1>
      <p className="mt-2 text-slate-500">
        {item ? `This page will be built in Phase ${item.phase}.` : "We could not find that page."}
      </p>
    </div>
  );
}
