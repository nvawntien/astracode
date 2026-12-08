package main

import (
	"go-judge-system/pkg/config"
	pkglogger "go-judge-system/pkg/logger"
	"go.uber.org/zap"
)

var (
	version   = "dev"
	buildTime = "unknown"
	commitSHA = "unknown"
)

func main() {
	bootstrap := pkglogger.NewLogger(config.LoggerConfig{Service: "problem-service", Version: version}, "release")
	cfg, err := config.LoadServerConfig()
	if err != nil {
		bootstrap.Fatal("Service initialization failed", zap.String("error_type", "configuration"))
	}

	pkglogger.ConfigureIdentity(cfg, "problem-service", version)
	bootstrap = pkglogger.NewLogger(cfg.Logger, "release")
	app, err := InitializeApp(cfg)
	if err != nil {
		bootstrap.Fatal("Service initialization failed", zap.String("error_type", "configuration"))
	}

	if err := app.Run(); err != nil {
		app.Logger.Fatal("Service stopped with failure", zap.String("error_type", "runtime"))
	}
	app.Logger.Info("Service shutdown completed", zap.String("event", "service.shutdown.completed"))
}
