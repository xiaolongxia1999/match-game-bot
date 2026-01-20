conda activate jiangzhiqiang-py310

# export MATCH_API_BASE_URL=http://172.20.41.246:32766/api/Algorithm
export MATCH_API_BASE_URL=http://172.28.164.242:9002/api/Algorithm # 服务器
# nohup python ./train.py > train.log 2>&1 &
python ./train.py