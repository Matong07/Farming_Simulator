// Copyright Epic Games, Inc. All Rights Reserved.
// Use of this file is governed by the Unreal Engine End User License Agreement in LICENSE.txt (https://www.unrealengine.com/eula), unless a custom license from Epic governs your use.

#include "UI/DreamFarmPauseWidget.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Styling/CoreStyle.h"

TSharedRef<SWidget> UDreamFarmPauseWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UOverlay* RootOverlay = WidgetTree->ConstructWidget<UOverlay>(UOverlay::StaticClass(), TEXT("RootOverlay"));
		WidgetTree->RootWidget = RootOverlay;

		UBorder* DimBackground = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("DimBackground"));
		DimBackground->SetBrushColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.55f));
		DimBackground->SetPadding(FMargin(0.0f));

		if (UOverlaySlot* DimSlot = RootOverlay->AddChildToOverlay(DimBackground))
		{
			DimSlot->SetHorizontalAlignment(HAlign_Fill);
			DimSlot->SetVerticalAlignment(VAlign_Fill);
		}

		UBorder* PanelBorder = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("PausePanel"));
		PanelBorder->SetBrushColor(FLinearColor(0.09f, 0.12f, 0.10f, 0.94f));
		PanelBorder->SetPadding(FMargin(36.0f, 28.0f));

		if (UOverlaySlot* PanelSlot = RootOverlay->AddChildToOverlay(PanelBorder))
		{
			PanelSlot->SetHorizontalAlignment(HAlign_Center);
			PanelSlot->SetVerticalAlignment(VAlign_Center);
		}

		UVerticalBox* ContentBox = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("ContentBox"));
		PanelBorder->SetContent(ContentBox);

		TitleText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("TitleText"));
		TitleText->SetText(FText::FromString(TEXT("DREAMFARM - PAUSED")));
		TitleText->SetColorAndOpacity(FSlateColor(FLinearColor(0.95f, 0.96f, 0.90f, 1.0f)));
		TitleText->SetJustification(ETextJustify::Center);
		FSlateFontInfo TitleFont = TitleText->GetFont();
		TitleFont.Size = 24;
		TitleText->SetFont(TitleFont);

		if (UVerticalBoxSlot* TitleSlot = ContentBox->AddChildToVerticalBox(TitleText))
		{
			TitleSlot->SetHorizontalAlignment(HAlign_Center);
			TitleSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 10.0f));
		}

		HintText = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("HintText"));
		HintText->SetText(FText::FromString(TEXT("Press Resume or P / ESC to return to gameplay")));
		HintText->SetColorAndOpacity(FSlateColor(FLinearColor(0.75f, 0.80f, 0.75f, 1.0f)));
		HintText->SetJustification(ETextJustify::Center);
		FSlateFontInfo HintFont = HintText->GetFont();
		HintFont.Size = 13;
		HintText->SetFont(HintFont);

		if (UVerticalBoxSlot* HintSlot = ContentBox->AddChildToVerticalBox(HintText))
		{
			HintSlot->SetHorizontalAlignment(HAlign_Center);
			HintSlot->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 20.0f));
		}

		ResumeButton = WidgetTree->ConstructWidget<UButton>(UButton::StaticClass(), TEXT("ResumeButton"));
		ResumeButton->SetBackgroundColor(FLinearColor(0.24f, 0.52f, 0.28f, 1.0f));
		ResumeButton->OnClicked.AddUniqueDynamic(this, &UDreamFarmPauseWidget::HandleResumeClicked);

		UTextBlock* ResumeLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("ResumeLabel"));
		ResumeLabel->SetText(FText::FromString(TEXT("Resume")));
		ResumeLabel->SetColorAndOpacity(FSlateColor(FLinearColor::White));
		ResumeLabel->SetJustification(ETextJustify::Center);
		FSlateFontInfo ButtonFont = ResumeLabel->GetFont();
		ButtonFont.Size = 16;
		ResumeLabel->SetFont(ButtonFont);
		ResumeButton->SetContent(ResumeLabel);

		if (UVerticalBoxSlot* ButtonSlot = ContentBox->AddChildToVerticalBox(ResumeButton))
		{
			ButtonSlot->SetHorizontalAlignment(HAlign_Center);
			ButtonSlot->SetPadding(FMargin(12.0f, 4.0f));
		}
	}

	return Super::RebuildWidget();
}

void UDreamFarmPauseWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetIsFocusable(true);
}

void UDreamFarmPauseWidget::HandleResumeClicked()
{
	OnResumeRequested.Broadcast();
}
