# 04 実験索引・再現

現存するコードとデータを原形で収録。互換性が変わり得るため、旧実験の実行環境や出力先は各README確認。Python: numpy/pandas/scipy/matplotlib/scikit-learn。C++17: g++、グラフは pandas/matplotlib。出力の旧絶対パス（/mnt/data）などは必要に応じ作業コピーで調整。

| 順序 | 実験 | 保存先 |
|---|---|---|
| 01 | 正規化資源・辺縁から人口拡散・seed42 | inputs/, sources/ |
| 02 | 首都69、到着日・本隊・防衛格差、資源集約 | baseline/, inputs/ |
| 03 | 階層従属と防衛・独立・派閥交渉 | experiment/ |
| 04 | 40/45/50%独立・連続従属・300年 | longrun/experiment/ |
| 05 | 実戦・仮想戦の距離係数教師/検定 | longrun/calibration*/, longrun/submission_calibration/ |
| 06 | 1.30外交閾値、距離優先、膠着、下位国境 | longrun/distance_policy/, deadlock/, subtree_policy/ |
| 07 | 戦争外交統合、年初政治、早期終了 | longrun/unified_policy/, annual_politics/ |
| 08 | 分裂・5年継続吸収 | longrun/fragmentation/, absorption/ |
| 09 | 宗主国直轄成分と比較・1〜10%吸収 | longrun/faction_revision/, faction_sweep/ |
| 10 | 最初の7市場・全量売買 | market7/ |
| 11 | 国内優先、余剰不足、産金、1G元手 | market7_net/ |

直近の政治再現：アーカイブのルートにて `OPENBLAS_NUM_THREADS=1 python longrun/faction_revision/test_revision.py` ではなく、旧相対パスを維持するため **longrun を作業ディレクトリにする**。そこで `OPENBLAS_NUM_THREADS=1 python faction_revision/test_revision.py`、同じ場所から `python faction_sweep/run_sweep.py 10`。過去出力の上書きに注意。

市場再現：market7 または market7_net の README.md を参照。後者は `g++ -O2 -std=c++17 sim.cpp -o sim`、別ディレクトリに移動し `../sim 1`（元手あり）または `../sim 0`（なし）。1回でA/Bを計算する。既存CSVと checks.txt は過去実測。現スナップショット収録時の新規再現・正式CIは別途記録。

限界：初期の全ファイルや全中間状態が現存しているとは限らない（例：初期人口PCA図など）。このスナップショットは取得できた作業領域の資料、実験結果・コード、および会話上のモデルの要約。後日ライブラリに残る未収録成果を追加し、検証履歴を整備する。原本を上書きしない。
