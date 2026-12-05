Code: Làm sạch dữ liệu, lấy mẫu, chia tập và kiểm tra rò rỉ (experiments/src/01_basketrec_experiments.py) {#code:preprocessing-impl}
```python
def clean_prior(prior: pd.DataFrame, products: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """Loai dong thieu ma, dong trung (order_id, product_id), ma san pham la; ghi so dong sau tung buoc."""
    steps = [("Đọc order_products__prior", prior["order_id"].nunique(), len(prior), "")]
    before = len(prior)
    prior = prior.dropna(subset=["order_id", "product_id"])
    steps.append(("Loại dòng thiếu order_id hoặc product_id", prior["order_id"].nunique(), len(prior),
                  f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    before = len(prior)
    prior = prior.drop_duplicates(["order_id", "product_id"])
    steps.append(("Loại dòng trùng (order_id, product_id)", prior["order_id"].nunique(), len(prior),
                  f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    before = len(prior)
    prior = prior[prior["product_id"].isin(products["product_id"])]
    steps.append(("Loại dòng có product_id không có trong products.csv", prior["order_id"].nunique(),
                  len(prior), f"Loại {fmt_vi(before - len(prior), 0)} dòng"))
    return prior, steps


def sample_and_split(prior: pd.DataFrame, sample_cfg: dict, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    all_ids = np.sort(prior["order_id"].unique())
    chosen = rng.choice(all_ids, size=sample_cfg["n_orders"], replace=False)
    perm = rng.permutation(chosen)
    n_train, n_valid = sample_cfg["n_train"], sample_cfg["n_valid"]
    splits = {"train": np.sort(perm[:n_train]), "valid": np.sort(perm[n_train:n_train + n_valid]),
              "test": np.sort(perm[n_train + n_valid:])}
    splits["dev"] = np.sort(np.concatenate([splits["train"], splits["valid"]]))
    return splits


def assert_no_leakage(splits: dict, sample_cfg: dict) -> None:
    """Ba tap roi nhau, dung kich thuoc; dev dung bang train cong validation."""
    train, valid, test = (set(splits[k].tolist()) for k in ("train", "valid", "test"))
    assert not (train & valid) and not (train & test) and not (valid & test), "Các tập bị chồng lấn"
    assert (len(train), len(valid), len(test)) == (sample_cfg["n_train"], sample_cfg["n_valid"],
                                                   sample_cfg["n_test"])
    assert set(splits["dev"].tolist()) == train | valid
    assert len(train) + len(valid) + len(test) == sample_cfg["n_orders"]
```
