# 🗺️ Java `Map`: `compute()` vs `computeIfAbsent()` vs `computeIfPresent()`

Stop writing `if (map.containsKey(k))` boilerplate. These three methods let you safely read, initialize, update, or remove `Map` entries in a single, expressive call.

---

## ⚡ TL;DR: The 3-Second Mental Model

* **`computeIfAbsent()`** → *"Only run if missing (or `null`)."* (Best for **initializing** collections/defaults)
* **`computeIfPresent()`** → *"Only run if already there (and non-`null`)."* (Best for **updating** existing entries)
* **`compute()`** → *"Always run, no matter what."* (Best for **full control** over both cases)

### 📊 Quick Comparison

| Scenario / Behavior | `computeIfAbsent()` | `computeIfPresent()` | `compute()` |
| :--- | :---: | :---: | :---: |
| **Key exists (non-`null`)** | ⏭️ Skips lambda | ✅ Runs lambda | ✅ Runs lambda |
| **Key is missing** | ✅ Runs lambda | ⏭️ Skips lambda | ✅ Runs lambda |
| **Key exists (`null` value)** | ✅ Runs lambda | ⏭️ Skips lambda | ✅ Runs lambda |
| **Lambda parameters** | `(k)` | `(k, v)` | `(k, v)` |
| **If lambda returns `null`** | Does nothing (no insert) | 🗑️ Removes key | 🗑️ Removes key |
| **Return value** | Existing or newly computed `V` | Newly computed `V` (or `null`) | Newly computed `V` (or `null`) |

---

## 🛠️ The Example Setup

All examples below use a `Map` storing a list of timestamped values per key:

```java
private final Map<String, List<ValueAndTs>> store = new HashMap<>();
```

> **Note on Return Types:** All three methods return the **map value (`V`)**—in this case, a `List<ValueAndTs>` (or `null`). They never return the key, a `boolean`, or the result of `List.add()`.

---

## 1. `computeIfAbsent()` — The Initializer

**Runs the lambda only when the key is missing or mapped to `null`.**

```java
List<ValueAndTs> list = store.computeIfAbsent("foo", k -> new ArrayList<>());
```

* **Key exists (non-`null`):** Skips the lambda and returns the **existing** list.
* **Key is missing or `null`:** Runs the lambda, stores the new list under `"foo"`, and returns it.
* **Lambda returns `null`:** Nothing is inserted into the map; returns `null`.

### 🏆 Best Practice: Chaining `.add()` (Ideal for `set()`)

```java
void set(String key, String value, int timestamp) {
    store.computeIfAbsent(key, k -> new ArrayList<>())
         .add(new ValueAndTs(value, timestamp));
}
```

**Why this works so cleanly:**
1. `computeIfAbsent()` guarantees you get a `List<ValueAndTs>` back (either the existing one or a brand-new one already stored in the map).
2. `.add(...)` is called directly on **that returned list**. *(Note: `List.add()` returns a `boolean`, not the list).*

---

## 2. `computeIfPresent()` — The Updater

**Runs the lambda only when the key exists AND its value is not `null`.**

```java
List<ValueAndTs> list = store.computeIfPresent("foo", (k, v) -> {
    v.add(new ValueAndTs("bar", 1));
    return v;
});
```

* **Key exists (non-`null`):** Runs the lambda with the existing list `v`, stores the returned list, and returns it.
* **Key is missing or `null`:** Skips the lambda completely, leaves the map untouched, and returns `null`.
* **Lambda returns `null`:** **Removes** the key from the map and returns `null`.

---

## 3. `compute()` — The All-in-One

**Always runs the lambda, whether the key exists or not.**

```java
List<ValueAndTs> list = store.compute("foo", (k, v) -> {
    if (v == null) {
        v = new ArrayList<>();
    }
    v.add(new ValueAndTs("bar", 1));
    return v;
});
```

* **Key exists (non-`null`):** `v` is the existing list. Updates, stores, and returns the lambda's result.
* **Key is missing or `null`:** `v` is `null`. Creates a new list, stores it, and returns the lambda's result.
* **Lambda returns `null`:** **Removes** the key from the map (if present) and returns `null`.

---

## ⚠️ Gotchas & Pro Tips

* **Returning `null` = Deletion:** In `compute()` and `computeIfPresent()`, returning `null` from your lambda acts as a `map.remove(key)`. In `computeIfAbsent()`, it simply aborts the insertion.
* **Thread Safety:** `HashMap` is not thread-safe. If multiple threads access `store` concurrently, switch to `ConcurrentHashMap` (where these compute methods are atomic!) and be mindful of thread safety on the `ArrayList` itself.
* **Time-Based Key-Value Store Tip:** If you're using this for a time-based key-value store with binary search, ensure timestamps for each key are inserted in sorted order.