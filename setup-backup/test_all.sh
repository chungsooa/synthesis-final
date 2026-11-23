source "$(conda info --base)/etc/profile.d/conda.sh"
RXN="CC(=O)OC(C)=O.O=C(O)c1ccccc1O>>CC(=O)Oc1ccccc1C(=O)O"

echo "===== 1) AiZynthFinder"
conda activate aizynth-env
cd ~ && aizynthcli --config ~/aizynth_data/config.yml --smiles "CC(=O)Oc1ccccc1C(=O)O" 2>&1 | grep -E "is solved|precursors in stock"

echo "===== 2) Parrot"
conda activate parrot_cpu_env
cd ~/Parrot && python inference.py --config_path configs/config_inference_use_uspto.yaml --input_path test_files/input_demo.txt --output_path test_files/predicted_conditions.csv --num_workers 2 --inference_batch_size 8 --gpu -1 > /dev/null 2>&1
head -3 test_files/predicted_conditions.csv | cut -c1-120

echo "===== 3) context_recommender (서버가 꺼져 있으면 아래에 안내가 나와요)"
curl -s -m 5 0.0.0.0:9901/health || echo "서버 꺼짐 → conda activate context-env; cd ~/context_recommender; nohup uvicorn app.main:app --host 0.0.0.0 --port 9901 > server.log 2>&1 &"
echo

echo "===== 4) rxn_yields"
conda activate yields
cd ~/rxn_yields && python predict_demo.py 2>&1 | grep -E "실제"

echo "===== 5) DRFP"
conda activate drfp-env
python -c "from drfp import DrfpEncoder; fp=DrfpEncoder.encode('$RXN')[0]; print('DRFP 지문 길이:', len(fp), '| 켜진 비트 수:', int(fp.sum()))"
