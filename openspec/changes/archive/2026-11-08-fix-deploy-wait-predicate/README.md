# fix-deploy-wait-predicate

承接表 add-deploy-wait-semantics row 1：deploy.sh job_run 等待谓词只等 complete，失败 Job 空等 3600s；改任一终态即返回
