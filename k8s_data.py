"""Practice platform of the Kubernetes for AI Platforms internship (CareerByteCode). Plain Python 3, nothing to install, offline.
Every set (1-20) is the AI platform of another business: a model API (an LLM on a GPU node), a web app, their Services,
config, a quota and a network policy, with 3 mistakes planted in the manifests.
Cluster = a small Kubernetes SIMULATOR in plain Python: nodes, a scheduler (requests, taints, node selectors), Services and
endpoints, readiness, rolling updates, an autoscaler and a quota. Later you run the same manifests on a real cluster
(kind or minikube on a laptop): kubectl accepts JSON as well as YAML."""
import copy, math, random

SHOPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
         "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
         "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
MISTAKES = ["latest", "no_requests", "no_probe", "root", "env_secret", "gpu_toleration", "selector", "replicas_quota"]
MISTAKE_TEXT = {"latest": "image tag :latest (you never know what runs)", "no_requests": "no CPU/memory requests (scheduler is blind)",
                "no_probe": "no readiness probe (traffic goes to pods that are not ready)", "root": "container may run as root",
                "env_secret": "a secret written straight into env", "gpu_toleration": "GPU pod cannot land on the GPU node (no toleration)",
                "selector": "Service selector matches no pods (0 endpoints)", "replicas_quota": "more replicas than the namespace quota allows"}


def shop(s):
    s = max(1, min(20, int(s))); r = random.Random(8100 + s); slug = SHOPS[s - 1].lower().replace(" ", "-")
    return {"set": s, "biz": SHOPS[s - 1], "city": CITIES[s - 1], "kind": "AI platform", "ns": slug, "mistakes": sorted(r.sample(MISTAKES, 3)),
            "model": r.choice(["llama-3.2-1b", "qwen2.5-1.5b", "phi-3-mini", "gemma-2-2b"]), "web_cpu": r.choice([200, 250, 300])}


def expected(s):
    return shop(s)["mistakes"]


def cpu(v):
    v = str(v); return int(v[:-1]) if v.endswith("m") else int(float(v) * 1000)


def mem(v):
    v = str(v)
    return int(v[:-2]) if v.endswith("Mi") else int(float(v[:-2]) * 1024) if v.endswith("Gi") else int(v)


def manifests(s, plant=None):
    """The JSON manifests of set s (list of objects). plant = the mistakes to put in (default: the set's own); set() = clean."""
    A = shop(s); P = set(A["mistakes"] if plant is None else plant); ns = A["ns"]
    def dep(name, image, rep, req, extra_spec=None, labels=None):
        c = {"name": name, "image": image, "ports": [{"containerPort": 8000}],
             "securityContext": {"runAsNonRoot": True, "allowPrivilegeEscalation": False}}
        if "root" in P and name == "web":
            c["securityContext"] = {}
        if not ("no_requests" in P and name == "web"):
            c["resources"] = {"requests": req, "limits": {"cpu": req["cpu"], "memory": req["memory"]}}
        if not ("no_probe" in P and name == "model-api"):
            c["readinessProbe"] = {"httpGet": {"path": "/health", "port": 8000}, "periodSeconds": 5}
        if name == "model-api":
            c["env"] = [{"name": "MODEL", "valueFrom": {"configMapKeyRef": {"name": "model-config", "key": "MODEL"}}},
                        {"name": "HF_TOKEN", "valueFrom": {"secretKeyRef": {"name": "model-secrets", "key": "HF_TOKEN"}}}]
            if "env_secret" in P:
                c["env"][1] = {"name": "HF_TOKEN", "value": "hf-demo-" + str(1000 + 7 * s)}
        spec = {"replicas": rep, "selector": {"matchLabels": labels or {"app": name}},
                "template": {"metadata": {"labels": labels or {"app": name}}, "spec": {"containers": [c], **(extra_spec or {})}}}
        return {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": {"name": name, "namespace": ns}, "spec": spec}
    gpu_spec = {"nodeSelector": {"accelerator": "gpu"}}
    if "gpu_toleration" not in P:
        gpu_spec["tolerations"] = [{"key": "gpu", "operator": "Equal", "value": "true", "effect": "NoSchedule"}]
    model = dep("model-api", f"ghcr.io/cbc-practice/model-api:{'latest' if 'latest' in P else '1.4.2'}", 1,
                {"cpu": "2", "memory": "8Gi", "nvidia.com/gpu": "1"}, gpu_spec)
    web = dep("web", "ghcr.io/cbc-practice/shop-web:2.1.0", 6 if "replicas_quota" in P else 3, {"cpu": f"{A['web_cpu']}m", "memory": "256Mi"})
    svc = lambda name, sel: {"apiVersion": "v1", "kind": "Service", "metadata": {"name": name, "namespace": ns},
                             "spec": {"selector": sel, "ports": [{"port": 80, "targetPort": 8000}]}}
    return [{"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "model-config", "namespace": ns}, "data": {"MODEL": A["model"], "MAX_TOKENS": "300"}},
            {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "model-secrets", "namespace": ns}, "type": "Opaque", "data": {"HF_TOKEN": "PUT-IT-IN-WITH-KUBECTL"}},
            {"apiVersion": "v1", "kind": "ResourceQuota", "metadata": {"name": "team-quota", "namespace": ns}, "spec": {"hard": {"requests.cpu": "4", "requests.memory": "12Gi", "pods": "6"}}},
            model, web, svc("model-api", {"app": "model-api"}), svc("web", {"app": "website"} if "selector" in P else {"app": "web"}),
            {"apiVersion": "networking.k8s.io/v1", "kind": "NetworkPolicy", "metadata": {"name": "model-api-from-web", "namespace": ns},
             "spec": {"podSelector": {"matchLabels": {"app": "model-api"}}, "ingress": [{"from": [{"podSelector": {"matchLabels": {"app": "web"}}}]}]}}]


def _s(v):
    if v is True or v is False:
        return str(v).lower()
    if v == {} or v == []:
        return str(v).replace("'", "")
    if isinstance(v, str) and (v in ("true", "false") or v.replace(".", "").isdigit()):
        return f'"{v}"'
    return str(v)


def to_yaml(o, ind=0):
    """Prints a manifest the way you will see it in YAML files."""
    sp = "  " * ind; out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)) and v:
                out.append(f"{sp}{k}:"); out.append(to_yaml(v, ind + 1))
            else:
                out.append(f"{sp}{k}: {_s(v)}")
    else:
        for v in o:
            t = to_yaml(v, ind + 1).lstrip() if isinstance(v, (dict, list)) else _s(v)
            out.append(f"{sp}- " + t.replace("\n" + "  " * (ind + 1), "\n" + sp + "  "))
    return "\n".join(out)


class Cluster:
    """A small Kubernetes simulator: 3 CPU nodes + 1 GPU node (tainted gpu=true:NoSchedule, label accelerator=gpu)."""
    def __init__(self, s):
        self.nodes = {f"cpu-{i}": {"cpu": 4000, "mem": 16384, "gpu": 0, "labels": {}, "taints": []} for i in (1, 2, 3)}
        self.nodes["gpu-1"] = {"cpu": 8000, "mem": 32768, "gpu": 1, "labels": {"accelerator": "gpu"}, "taints": [{"key": "gpu", "value": "true", "effect": "NoSchedule"}]}
        self.objs = {}; self.pods = []; self.events = []; self.n = 0; self.quota = None

    def apply(self, m):
        k = (m["kind"], m["metadata"]["name"]); self.objs[k] = copy.deepcopy(m)
        if m["kind"] == "ResourceQuota":
            h = m["spec"]["hard"]; self.quota = {"cpu": cpu(h["requests.cpu"]), "mem": mem(h["requests.memory"]), "pods": int(h["pods"])}
        self.reconcile()
        return f"{m['kind'].lower()}/{m['metadata']['name']} configured"

    def free(self, node):
        n = self.nodes[node]; used = [p for p in self.pods if p["node"] == node]
        return {"cpu": n["cpu"] - sum(p["req"]["cpu"] for p in used), "mem": n["mem"] - sum(p["req"]["mem"] for p in used),
                "gpu": n["gpu"] - sum(p["req"]["gpu"] for p in used)}

    def _req(self, c):
        r = c.get("resources", {}).get("requests", {})
        return {"cpu": cpu(r.get("cpu", "0m")), "mem": mem(r.get("memory", "0Mi")), "gpu": int(r.get("nvidia.com/gpu", 0))}

    def _place(self, p):
        why = []
        if self.quota:
            live = [x for x in self.pods if x["node"]]
            if len(live) + 1 > self.quota["pods"] or sum(x["req"]["cpu"] for x in live) + p["req"]["cpu"] > self.quota["cpu"]:
                return None, "exceeded quota team-quota"
        for name in sorted(self.nodes, key=lambda n: -self.free(n)["cpu"]):
            n = self.nodes[name]; f = self.free(name)
            if any(n["labels"].get(k) != v for k, v in p["spec"].get("nodeSelector", {}).items()):
                why.append("node selector"); continue
            tol = {(t.get("key"), t.get("value")) for t in p["spec"].get("tolerations", [])}
            if any((t["key"], t["value"]) not in tol for t in n["taints"]):
                why.append("untolerated taint gpu=true"); continue
            if p["req"]["cpu"] > f["cpu"] or p["req"]["mem"] > f["mem"] or p["req"]["gpu"] > f["gpu"]:
                why.append("insufficient " + ("gpu" if p["req"]["gpu"] > f["gpu"] else "cpu" if p["req"]["cpu"] > f["cpu"] else "memory")); continue
            return name, ""
        return None, "0/4 nodes available: " + ", ".join(sorted(set(why)))

    def reconcile(self):
        for (kind, name), d in sorted(self.objs.items()):
            if kind != "Deployment":
                continue
            tpl = d["spec"]["template"]; c = tpl["spec"]["containers"][0]
            mine = [p for p in self.pods if p["owner"] == name]
            for p in mine[d["spec"]["replicas"]:]:
                self.pods.remove(p)
            for _ in range(d["spec"]["replicas"] - len(mine)):
                self.n += 1
                p = {"name": f"{name}-{self.n:04d}", "owner": name, "labels": dict(tpl["metadata"]["labels"]), "image": c["image"],
                     "spec": tpl["spec"], "req": self._req(c), "probe": "readinessProbe" in c, "node": None, "why": ""}
                p["node"], p["why"] = self._place(p)
                self.pods.append(p)
                self.events.append(f"{p['name']}: " + (f"Scheduled on {p['node']}" if p["node"] else f"FailedScheduling: {p['why']}"))
        for p in self.pods:
            if not p["node"]:
                p["node"], p["why"] = self._place(p)

    def status(self, p):
        if not p["node"]:
            return "Pending"
        return "Running" if not p["probe"] or "broken" not in p["image"] else "NotReady"

    def ready(self, p):
        return bool(p["node"]) and ("broken" not in p["image"] or not p["probe"])

    def get_pods(self):
        return [(p["name"], self.status(p), p["node"] or "-", p["why"]) for p in self.pods]

    def endpoints(self, svc):
        sel = self.objs[("Service", svc)]["spec"]["selector"]
        return [p["name"] for p in self.pods if self.ready(p) and all(p["labels"].get(k) == v for k, v in sel.items())]

    def set_image(self, dep, image):
        """Rolling update, one pod at a time (maxUnavailable 0): a new pod must be READY before an old one goes."""
        d = self.objs[("Deployment", dep)]; old = d["spec"]["template"]["spec"]["containers"][0]["image"]
        d["spec"]["template"]["spec"]["containers"][0]["image"] = image
        olds = [p for p in self.pods if p["owner"] == dep and p["image"] == old]; done = 0
        for o in olds:
            self.n += 1
            p = dict(o, name=f"{dep}-{self.n:04d}", image=image, node=None); p["node"], p["why"] = self._place(dict(p, req={"cpu": 0, "mem": 0, "gpu": 0}))
            self.pods.append(p)
            if not self.ready(p):
                self.events.append(f"{p['name']}: Readiness probe failed; rollout paused")
                return f"rollout stuck: {done}/{len(olds)} pods updated, old pods still serving"
            self.pods.remove(o); done += 1
        return f"rollout complete: {done}/{len(olds)} pods updated"

    def rollback(self, dep, image):
        bad = [p for p in self.pods if p["owner"] == dep and not self.ready(p)]
        for p in bad:
            self.pods.remove(p)
        self.objs[("Deployment", dep)]["spec"]["template"]["spec"]["containers"][0]["image"] = image
        return f"rolled back to {image}, removed {len(bad)} broken pod(s)"

    def scale(self, dep, n):
        self.objs[("Deployment", dep)]["spec"]["replicas"] = n; self.reconcile()
