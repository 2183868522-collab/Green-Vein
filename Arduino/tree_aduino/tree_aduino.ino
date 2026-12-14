
/*
  Green Vein
  光敏传感器数据采集
  D2、D3、D4 数字接口版本

  功能：
  1. 波特率9600
  2. 50ms读取间隔
  3. 每个传感器采样5次
  4. 自适应平滑滤波
  5. 输出0-100格式
  6. 三路数据以逗号分隔

  硬件接线：
  光敏传感器1：DO -> D2
  光敏传感器2：DO -> D3
  光敏传感器3：DO -> D4

  所有传感器：
  VCC -> 5V
  GND -> GND

  注意：
  DO为数字输出，仅能识别明暗阈值。
  0-100中的中间数值为平滑过渡值。
*/

// 引脚定义
const int lightSensor1 = 2;
const int lightSensor2 = 3;
const int lightSensor3 = 4;

// 采样与平滑参数
const int sampleCount = 5;
const unsigned long readInterval = 50;

const float smoothFactorLow = 0.15;
const float smoothFactorHigh = 0.3;

const int deadZoneLow = 1;
const int deadZoneHigh = 2;

const int baselineOffset = 1;

unsigned long lastReadTime = 0;

// 存储平滑后的数值
float smoothVal1 = 0.0;
float smoothVal2 = 0.0;
float smoothVal3 = 0.0;

// 阈值参数
const int lowThreshold = 30;


void setup() {

  // 初始化串口
  Serial.begin(9600);

  // 设置传感器引脚
  pinMode(lightSensor1, INPUT);
  pinMode(lightSensor2, INPUT);
  pinMode(lightSensor3, INPUT);

  delay(500);

  // 串口表头
  Serial.println("Light1,Light2,Light3");

  // 初始化平滑值
  smoothVal1 = mapLight(
    readAverage(lightSensor1, sampleCount)
  );

  smoothVal2 = mapLight(
    readAverage(lightSensor2, sampleCount)
  );

  smoothVal3 = mapLight(
    readAverage(lightSensor3, sampleCount)
  );
}


void loop() {

  if (millis() - lastReadTime >= readInterval) {

    lastReadTime = millis();

    // 1. 读取数字信号
    int raw1 = readAverage(
      lightSensor1, sampleCount
    );

    int raw2 = readAverage(
      lightSensor2, sampleCount
    );

    int raw3 = readAverage(
      lightSensor3, sampleCount
    );

    // 2. 映射至0-100
    float mapped1 = mapLight(raw1);
    float mapped2 = mapLight(raw2);
    float mapped3 = mapLight(raw3);

    // 3. 自适应平滑
    smoothVal1 = adaptiveSmoothFilter(
      smoothVal1, mapped1
    );

    smoothVal2 = adaptiveSmoothFilter(
      smoothVal2, mapped2
    );

    smoothVal3 = adaptiveSmoothFilter(
      smoothVal3, mapped3
    );

    // 4. 串口输出
    printSensorValues();
  }
}


/*
  串口输出
*/
void printSensorValues() {

  Serial.print(smoothVal1, 1);
  Serial.print(",");

  Serial.print(smoothVal2, 1);
  Serial.print(",");

  Serial.println(smoothVal3, 1);
}


/*
  数字信号映射到0-100

  常见HW-072模块：
  LOW  = 光照超过阈值
  HIGH = 光照低于阈值

  如果实际方向相反，
  交换下面两个返回值。
*/
float mapLight(int raw) {

  if (raw == LOW) {
    return 100.0;
  } else {
    return 0.0;
  }
}


/*
  自适应平滑滤波
*/
float adaptiveSmoothFilter(
  float lastVal,
  float newVal
) {

  newVal = constrain(newVal, 0, 100);

  // 自适应死区
  int currentDeadZone =
    (lastVal < lowThreshold)
    ? deadZoneLow
    : deadZoneHigh;

  if (abs(newVal - lastVal) < currentDeadZone) {
    return lastVal;
  }

  // 分段平滑系数
  float currentSmoothFactor =
    (lastVal < lowThreshold)
    ? smoothFactorLow
    : smoothFactorHigh;

  float smoothed =
    lastVal * (1 - currentSmoothFactor)
    + newVal * currentSmoothFactor;

  // 低光区精度调整
  if (lastVal < lowThreshold) {
    smoothed = round(smoothed * 2) / 2;
  }

  return constrain(smoothed, 0, 100);
}


/*
  多次采样取平均

  使用digitalRead()
  替代原来的analogRead()
*/
int readAverage(int pin, int count) {

  int sum = 0;

  for (int i = 0; i < count; i++) {

    sum += digitalRead(pin);

    delayMicroseconds(2000);
  }

  // 多数采样结果决定最终状态
  if (sum > count / 2) {
    return HIGH;
  } else {
    return LOW;
  }
}
