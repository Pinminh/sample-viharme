class Config:
    pass

cfg = Config()

cfg.img_dir = "data/images"

cfg.train_path = "data/train.json"
cfg.dev_path = "data/dev.json"
cfg.test_path = "data/test.json"

cfg.output_path = "output/predictions.json"
cfg.performance_path = "output/performance.json"