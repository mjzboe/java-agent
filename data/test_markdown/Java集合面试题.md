# Java集合面试题

## 1. ArrayList和LinkedList的区别

### ArrayList
- 基于动态数组实现
- 随机访问时间复杂度为O(1)
- 插入和删除操作时间复杂度为O(n)
- 内存连续，缓存友好
- 默认初始容量为16，扩容时容量翻倍

### LinkedList
- 基于双向链表实现
- 随机访问时间复杂度为O(n)
- 插入和删除操作时间复杂度为O(1)
- 内存不连续，需要额外存储指针
- 不需要扩容操作

## 2. HashMap的工作原理

### 基本结构
HashMap基于数组+链表/红黑树实现。内部维护一个Entry数组，每个Entry包含key、value、hash值和next指针。

### put过程
1. 计算key的hash值
2. 通过hash值确定数组下标 (index = hash & (length-1))
3. 如果该位置为空，直接插入
4. 如果该位置有元素，发生哈希冲突：
   - 遍历链表，如果key已存在则覆盖value
   - 如果key不存在，在链表头部插入新节点
   - 当链表长度超过8且数组长度超过64时，转换为红黑树

### get过程
1. 计算key的hash值
2. 找到对应的数组下标
3. 遍历该位置的链表或红黑树，找到对应的Entry
4. 返回value

### 容量与负载因子
- 默认初始容量：16
- 默认负载因子：0.75
- 当元素数量超过容量×负载因子时，进行扩容，新容量为旧容量的2倍

## 3. ConcurrentHashMap的实现原理

### 1.7版本
- 采用分段锁（Segment）实现
- 每个Segment类似于一个小型的HashMap
- 默认有16个Segment，最多支持16个线程并发
- 读写操作都需要获取Segment的锁

### 1.8版本
- 取消了Segment设计，采用CAS+synchronized实现
- 数组+链表/红黑树结构
- put操作：
  1. 使用CAS尝试设置Node
  2. 如果CAS失败，使用synchronized锁定当前Node
  3. 如果链表长度超过8且数组长度超过64，转换为红黑树
- get操作：不需要加锁，使用volatile保证可见性

### 优势
- 更细粒度的锁，并发性能更好
- 读写分离，读操作不加锁
- 内存占用更小

## 4. HashSet和HashMap的关系

HashSet内部使用HashMap实现：
- 使用HashMap的key来存储集合中的元素
- value使用一个固定的Object对象（PRESENT）
- 所有操作都是通过HashMap实现的

例如：
```java
public HashSet() {
    map = new HashMap<>();
}

public boolean add(E e) {
    return map.put(e, PRESENT) == null;
}
```