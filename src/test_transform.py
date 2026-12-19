from src import transform as t

for fn in [t.agg_transaction, t.agg_user, t.agg_merchant, t.map_transaction,
           t.map_user, t.map_merchant, t.top_transaction, t.top_user, t.top_merchant]:
    df = t.clean(fn())
    print("=" * 60)
    print(fn.__name__, df.shape)
    print(df.head(3))
    print("nulls:", int(df.isna().sum().sum()))

print(sorted(t.clean(t.agg_user())["state"].unique()))