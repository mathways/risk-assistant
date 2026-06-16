package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

type TransactionRequest struct {
	Amount               float64 `json:"amount"`
	Currency             string  `json:"currency"`
	Country              string  `json:"country"`
	MerchantCategory     string  `json:"merchant_category"`
	Hour                 int     `json:"hour"`
	UserAgeDays          int     `json:"user_age_days"`
	AvgTransactionAmount float64 `json:"avg_transaction_amount"`
	PreviousDeclines24h  int     `json:"previous_declines_24h"`
	TransactionsLastHour int     `json:"transactions_last_hour"`
	IsInternational      bool    `json:"is_international"`
	DeviceTrustScore     float64 `json:"device_trust_score"`
	IncludeAIExplanation bool    `json:"include_ai_explanation"`
}

func main() {
	payload := TransactionRequest{
		Amount:               2400,
		Currency:             "EUR",
		Country:              "IT",
		MerchantCategory:     "electronics",
		Hour:                 2,
		UserAgeDays:          12,
		AvgTransactionAmount: 120,
		PreviousDeclines24h:  2,
		TransactionsLastHour: 5,
		IsInternational:      true,
		DeviceTrustScore:     0.32,
		IncludeAIExplanation: false,
	}

	body, err := json.Marshal(payload)
	if err != nil {
		panic(err)
	}

	client := &http.Client{Timeout: 5 * time.Second}
	request, err := http.NewRequest(http.MethodPost, "http://127.0.0.1:8000/transactions/score", bytes.NewReader(body))
	if err != nil {
		panic(err)
	}
	request.Header.Set("Content-Type", "application/json")

	response, err := client.Do(request)
	if err != nil {
		panic(err)
	}
	defer response.Body.Close()

	responseBody, err := io.ReadAll(response.Body)
	if err != nil {
		panic(err)
	}

	fmt.Printf("Status: %s\n", response.Status)
	fmt.Println(string(responseBody))
}
