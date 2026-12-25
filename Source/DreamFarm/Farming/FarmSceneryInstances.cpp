#include "Farming/FarmSceneryInstances.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

AFarmSceneryInstances::AFarmSceneryInstances()
{
	PrimaryActorTick.bCanEverTick = false;
	InstancesComponent = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("SceneryInstances"));
	SetRootComponent(InstancesComponent);
	CollisionBoxes = CreateDefaultSubobject<UHierarchicalInstancedStaticMeshComponent>(TEXT("CollisionBoxes"));
	CollisionBoxes->SetupAttachment(InstancesComponent);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded()) CollisionBoxes->SetStaticMesh(Cube.Object);
	CollisionBoxes->SetVisibility(false);
	CollisionBoxes->SetHiddenInGame(true);
	CollisionBoxes->SetCollisionObjectType(ECC_WorldStatic);
	CollisionBoxes->SetCollisionResponseToAllChannels(ECR_Ignore);
	CollisionBoxes->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
}

void AFarmSceneryInstances::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	RebuildInstances();
}

void AFarmSceneryInstances::RebuildInstances()
{
	InstancesComponent->ClearInstances();
	InstancesComponent->SetStaticMesh(Mesh);
	InstancesComponent->SetMaterial(0, Material);
	InstancesComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	// Decorative instances never intercept placement or interaction traces.
	InstancesComponent->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
	InstancesComponent->SetCollisionResponseToChannel(ECC_Pawn, bBlockPlayers ? ECR_Block : ECR_Ignore);
	InstancesComponent->SetCullDistances(0, 16000);
	InstancesComponent->AddInstances(Instances, false);
	CollisionBoxes->ClearInstances();
	CollisionBoxes->SetCollisionEnabled(bBlockPlayers ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	if (bBlockPlayers) CollisionBoxes->AddInstances(Instances, false);
}
