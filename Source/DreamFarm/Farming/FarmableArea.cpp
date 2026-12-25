#include "Farming/FarmableArea.h"
#include "Components/BoxComponent.h"

AFarmableArea::AFarmableArea()
{
	PrimaryActorTick.bCanEverTick = false;
	AreaBounds = CreateDefaultSubobject<UBoxComponent>(TEXT("AreaBounds"));
	SetRootComponent(AreaBounds);
	AreaBounds->InitBoxExtent(FVector(500.0f, 500.0f, 150.0f));
	AreaBounds->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	AreaBounds->SetGenerateOverlapEvents(false);
}

bool AFarmableArea::ContainsWorldPoint(const FVector& Point) const
{
	if (!bEnabled || !IsValid(AreaBounds))
	{
		return false;
	}
	const FVector LocalPoint = AreaBounds->GetComponentTransform().InverseTransformPosition(Point);
	const FVector Extent = AreaBounds->GetUnscaledBoxExtent();
	return FMath::Abs(LocalPoint.X) <= Extent.X && FMath::Abs(LocalPoint.Y) <= Extent.Y
		&& FMath::Abs(LocalPoint.Z) <= Extent.Z;
}
