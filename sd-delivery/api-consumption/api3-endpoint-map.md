---
sidebar_position: 2
title: api3 endpoint map
---

# api3 endpoint map

Flat mapping of every api3 endpoint the app calls →
consuming feature → repository / usecase. This is the **bridge**
to sd-main docs.

> Paths below are the **logical** endpoints (the actual prefix is
> typically `/api3/...`). Verify exact paths against
> `lib/data/data_source/service/<name>/`.

## Auth & server

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/ping` | GET | check | AuthRepository | PingServerUseCase |
| `/time` | GET | check | AuthRepository | CheckTimeSkewUseCase |
| `/login` | POST | login | AuthRepository | LoginUseCase |
| `/logout` | POST | settings | AuthRepository | LogoutUseCase |
| `/profile` | GET | login | UserRepository | FetchProfileUseCase |

## Catalogs (pull at day-start sync)

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/products` | GET | sync | ProductRepository | PullProductsUseCase |
| `/clients` | GET | sync | ClientRepository | PullClientsUseCase |
| `/price-types` | GET | sync | PriceTypeRepository | PullPriceTypesUseCase |
| `/directions` | GET | sync | DirectionRepository | PullDirectionsUseCase |
| `/tasks?day=...` | GET | sync | TaskRepository | PullTasksUseCase |
| `/kpi/plan?date=...` | GET | sync | KpiRepository | PullKpiPlanUseCase |
| `/reasons` | GET | sync | ReasonRepository | PullReasonsUseCase |
| `/tara/types` | GET | sync | TaraRepository | PullTaraTypesUseCase |
| `/cities` | GET | sync | CityRepository | PullCitiesUseCase |
| `/config` | GET | sync | ConfigRepository | PullConfigUseCase |

## Orders

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/orders` | POST | order | OrderRepository | CreateOrderUseCase |
| `/orders/:id` | PUT | order | OrderRepository | UpdateOrderUseCase |
| `/orders/:id` | GET | order | OrderRepository | GetOrderUseCase |
| `/orders?client_id=...` | GET | order | OrderRepository | ListOrdersUseCase |
| `/clients/:id/top-products` | GET | product/order | ProductRepository | GetTopProductsUseCase |
| `/stock/check` | POST | order | StockRepository | CheckStockUseCase |

## Clients & photos

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/clients/:id` | PUT | client | ClientRepository | UpdateClientInfoUseCase |
| `/clients/:id/photos` | POST | client | PhotoRepository | UploadClientPhotoUseCase |
| `/clients/:id/photos/:pid/set-main` | POST | client | PhotoRepository | SetClientMainPhotoUseCase |
| `/clients/:id/photos/:pid` | DELETE | client | PhotoRepository | DeleteClientPhotoUseCase |
| `/clients/:id/consignments` | GET | client | ClientRepository | GetClientConsignmentsUseCase |
| `/visits` | POST | location/client | ClientRepository | LogVisitUseCase |

## Payments

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/payments` | POST | payment | PaymentRepository | SubmitPaymentUseCase |
| `/payments?client_id=...` | GET | payment | PaymentRepository | (refresh) |

## Debtors

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/debtors` | GET | debtor | DebtorRepository | RefreshDebtorsUseCase |
| `/debtors/:id/clear` | POST | debtor | DebtorRepository | ClearDebtUseCase |

## Defects / exchanges / returns

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/defects` | POST | defect | DefectRepository | CreateDefectUseCase |
| `/defects/:id` | GET | defect | DefectRepository | GetDefectUseCase |
| `/exchanges` | POST | exchange | ExchangeRepository | CreateExchangeUseCase |
| `/returns` | POST | return | ReturnRepository | CreateReturnUseCase |
| `/returns/:id` | GET | return | ReturnRepository | GetReturnUseCase |

## Tara

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/tara` | POST | tara | TaraRepository | SubmitTaraUseCase |

## Tasks

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/tasks/:id/complete` | POST | task | TaskRepository | CompleteTaskUseCase |
| `/tasks/:id/reject` | POST | task | TaskRepository | RejectTaskUseCase |

## Equipment / inventory / reports

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/clients/:id/equipment` | GET | equipment | InventoryRepository | GetClientEquipmentUseCase |
| `/equipment` | POST | equipment | InventoryRepository | SaveEquipmentUseCase |
| `/reports/equipment` | POST (multipart) | equipment | ReportRepository | SubmitEquipmentReportUseCase |

## Revise / KPI live

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/revise/confirm` | POST | revise | ReviseRepository | ConfirmReviseUseCase |

## Marking (CIS)

| Endpoint | Method | Feature | Repository | Usecase |
|---|---|---|---|---|
| `/marking/validate` | POST | marking | MarkingRepository | ValidateMarkingUseCase |
| `/marking/return` | POST | marking | MarkingRepository | ReturnMarkingUseCase |

## See also

- [API consumption overview](./overview.md)
- [Data layer](../architecture/data-layer.md)
- sd-main api3 reference (sd-doc)
